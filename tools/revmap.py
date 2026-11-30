#!/usr/bin/env python3
"""Map the addresses of one revision of a CPS3 game to another revision of the same game.

    revmap.py <old plain program> <new plain program> <game in build_jojoba.GAMES> [<name for the new entry>]

A later revision is the same program with code and data moved: mostly by a shift that grows through the image.
tools/build_jojoba.py builds its patch from a table of addresses of one revision (GAMES); this finds every one
of them in the other revision and prints the new table, with what each address rests on:

  code   the instructions at the address, PC-relative displacements masked (tools/sigfind.py), found once in the
         new program; or, when they are there more than once, the match the pointers agree with
  ptr    pointer pairs: where a stretch of the old program sits in the new one (64-byte blocks found once give
         the shift), the 32-bit words that differ between the two and are addresses on both sides are paired, old
         value -> new value. An address that is referred to anywhere is mapped by the votes of its pairs.
  shift  the address lies in a stretch that is in the new program as it is, moved by that stretch's shift, or
         between two such stretches that moved by the same amount

An address with no evidence, or with votes that disagree, stops the run. The build then checks the result once
more: build_jojoba.py asserts what every literal and table slot holds before it changes it.
"""
import collections
import os
import pprint
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sigfind import mask  # noqa: E402

BASE = 0x06000000
K = 64                      # bytes of a block that anchors the alignment


def is_ram(v):
    return 0x02000000 <= v < 0x02080000


def is_rom(v, size):
    return BASE + 0x400 <= v < BASE + size


class Map:
    def __init__(self, old, new):
        self.a, self.b = old, new
        self.size = len(old)
        aw = np.frombuffer(old, dtype='>u4').astype(np.uint64)
        bw = np.frombuffer(new, dtype='>u4').astype(np.uint64)
        self.aw, self.bw = aw, bw

        def hashes(w):
            n = len(w) - K // 4 + 1
            h = np.zeros(n, dtype=np.uint64)
            for i in range(K // 4):
                h = h * np.uint64(1000003) + w[i:i + n]
            return h
        ha, hb = hashes(aw), hashes(bw)
        order = np.argsort(hb, kind='stable')
        hs = hb[order]
        pos = np.searchsorted(hs, ha)
        pos[pos >= len(hs)] = 0
        nxt = np.r_[hs[1:], np.uint64(0)]
        once_b = (hs[pos] == ha) & (nxt[pos] != ha)
        # ... and the block is there once in the old program too (fill and repeated data anchor nothing)
        oa = np.argsort(ha, kind='stable')
        sa = ha[oa]
        dup = np.zeros(len(ha), bool)
        same = sa[1:] == sa[:-1]
        dup[oa[1:][same]] = True
        dup[oa[:-1][same]] = True
        ok = once_b & ~dup
        shift = (order[pos].astype(np.int64) - np.arange(len(ha))) * 4
        # the shift of every word position that an anchoring block covers
        n = len(aw)
        self.shift_at = np.full(n, np.iinfo(np.int64).min, dtype=np.int64)
        idx = np.nonzero(ok)[0]
        for k in range(K // 4):
            self.shift_at[idx + k] = shift[idx]
        self.known = self.shift_at != np.iinfo(np.int64).min
        # previous / next known shift for the positions between anchors
        kpos = np.nonzero(self.known)[0]
        self.kpos = kpos
        self.votes = collections.defaultdict(collections.Counter)
        self._pairs()

    def _pairs(self):
        """Pointer pairs from the words that differ, under the shift of the anchor before and the anchor after."""
        aw, bw, n = self.aw, self.bw, len(self.aw)
        kpos = self.kpos
        allpos = np.arange(n)
        pi = np.searchsorted(kpos, allpos, side='right') - 1
        ni = np.searchsorted(kpos, allpos, side='left')
        prev = np.where(pi >= 0, self.shift_at[kpos[np.clip(pi, 0, len(kpos) - 1)]], 0)
        nxt = np.where(ni < len(kpos), self.shift_at[kpos[np.clip(ni, 0, len(kpos) - 1)]], 0)
        # distance to the nearest anchor: far from any anchor the alignment is a guess, so no pairs from there
        dprev = allpos - kpos[np.clip(pi, 0, len(kpos) - 1)]
        dnext = kpos[np.clip(ni, 0, len(kpos) - 1)] - allpos
        near = (np.minimum(np.abs(dprev), np.abs(dnext)) <= 64)
        for s in (prev, nxt):
            q = allpos + s // 4
            ok = near & (q >= 0) & (q < n)
            av = aw
            bv = np.zeros(n, dtype=np.uint64)
            bv[ok] = bw[q[ok]]
            ram = ok & (av >= 0x02000000) & (av < 0x02080000) & (bv >= 0x02000000) & (bv < 0x02080000)
            rom = ok & (av >= BASE + 0x400) & (av < BASE + self.size) & (bv >= BASE + 0x400) & (bv < BASE + self.size)
            close = np.abs(av.astype(np.int64) - bv.astype(np.int64)) < 0x8000
            for i in np.nonzero((ram | rom) & close)[0]:
                self.votes[int(av[i])][int(bv[i])] += 1

    # ---- single addresses ----------------------------------------------------------------------------------------
    def h(self, d, x):
        return struct.unpack_from('>H', d, x - BASE)[0]

    def by_shift(self, addr):
        """The new address when addr lies in a stretch that is in the new program unchanged, or between two such
        stretches that moved by the same amount (data with addresses in it: the addresses changed, the layout
        did not); else None."""
        i = (addr - BASE) // 4
        if self.known[i]:
            return addr + int(self.shift_at[i])
        k = int(np.searchsorted(self.kpos, i))
        if 0 < k < len(self.kpos):
            lo, hi = int(self.kpos[k - 1]), int(self.kpos[k])
            if self.shift_at[lo] == self.shift_at[hi] and hi - lo <= 0x1000:
                return addr + int(self.shift_at[lo])
        return None

    def by_votes(self, addr):
        """(new address, votes for it, all votes) from the pointer pairs, or (None, 0, total)."""
        c = self.votes.get(addr)
        if not c:
            return None, 0, 0
        (best, nbest), = c.most_common(1)
        return best, nbest, sum(c.values())

    def by_code(self, addr, n=32):
        """All places in the new program that hold the n instructions at addr, displacements masked."""
        ops = [self.h(self.a, addr + 2 * i) for i in range(n)]
        ms = [mask(o) for o in ops]
        b16 = np.frombuffer(self.b, dtype='>u2').astype(np.uint32)
        cand = np.ones(len(b16) - n, dtype=bool)
        for i, (o, k) in enumerate(zip(ops, ms)):
            cand &= (b16[i:len(b16) - n + i] & k) == (o & k)
        return [BASE + 2 * int(i) for i in np.nonzero(cand)[0]]

    def code(self, addr, why=None):
        """The new address of code, and what it rests on."""
        v, nv, tot = self.by_votes(addr)
        s = self.by_shift(addr & ~3)
        if s is not None:
            s += addr & 3
        for n in (32, 20, 12):
            hits = self.by_code(addr, n)
            if len(hits) == 1:
                x = hits[0]
                if v is not None and v != x and nv * 2 > tot:
                    raise SystemExit(f'{addr:08X}: code found at {x:08X}, the pointers say {v:08X} ({nv} of {tot})')
                return x, f'code:{n}' + (f' ptr:{nv}/{tot}' if v == x else '') + (' shift' if s == x else '')
            if len(hits) > 1:
                for cand, label in ((v, f'ptr:{nv}/{tot}'), (s, 'shift')):
                    if cand in hits:
                        return cand, f'code:{n} (one of {len(hits)}) {label}'
        if v is not None and nv * 2 > tot and (s is None or s == v):
            return v, f'ptr:{nv}/{tot}' + (' shift' if s == v else '')
        if s is not None and v is None:
            return s, 'shift'
        raise SystemExit(f'{addr:08X}: code not found (pointers {v and hex(v)} {nv}/{tot}, shift {s and hex(s)})')

    def data(self, addr):
        """The new address of ROM data or a RAM variable: pointer pairs, cross-checked with the shift for ROM."""
        v, nv, tot = self.by_votes(addr)
        s = None
        if not is_ram(addr):
            s = self.by_shift(addr & ~3)
            if s is not None:
                s += addr & 3
        if v is not None and nv * 2 > tot:
            if s is not None and s != v:
                raise SystemExit(f'{addr:08X}: pointers say {v:08X} ({nv}/{tot}), its stretch moved to {s:08X}')
            return v, f'ptr:{nv}/{tot}' + (' shift' if s == v else '')
        if s is not None and v is None:
            return s, 'shift'
        raise SystemExit(f'{addr:08X}: no agreed evidence (pointers {v and hex(v)} {nv}/{tot}, shift {s and hex(s)})')

    def near(self, addr, base_old, base_new):
        """An address that nothing points at directly but that lies at a fixed distance from a mapped one."""
        return base_new + (addr - base_old)


def map_game(M, G, log):
    def code(a, what):
        x, why = M.code(a)
        log(f'  {what:28} {a:08X} -> {x:08X}  [{why}]')
        return x

    def data(a, what):
        x, why = M.data(a)
        log(f'  {what:28} {a:08X} -> {x:08X}  [{why}]')
        return x

    def rel(a, what, base_old, base_new):
        x = M.near(a, base_old, base_new)
        log(f'  {what:28} {a:08X} -> {x:08X}  [same distance from {base_old:08X} -> {base_new:08X}]')
        return x
    N = {}
    N['text_blocks'] = []
    for lo, hi, entries in G['text_blocks']:
        nlo = code(lo, 'text block')
        ne = [code(e, 'text entry') for e in entries]
        if any(y - nlo != x - lo for x, y in zip(entries, ne)):
            raise SystemExit(f'text block {lo:08X}: its entries moved by different amounts')
        N['text_blocks'].append((nlo, nlo + hi - lo, ne))
    N['pointers'] = {}
    for slot, (old, sym) in G['pointers'].items():
        nv = code(old, sym)
        # the slot: a literal in code or a table entry; both are found as "the word that holds the mapped value"
        ns = M.by_shift(slot)
        cands = [BASE + 4 * int(i) for i in np.nonzero(M.bw == nv)[0]]
        if ns is None or ns not in cands:
            v, nvv, tot = M.by_votes(slot)
            near = [c for c in cands if v == c]
            if len(cands) == 1:
                ns = cands[0]
            elif near:
                ns = near[0]
            else:
                # the slot's neighbors moved together: take the candidate at the shift of the nearest anchor
                i = (slot - BASE) // 4
                k = M.kpos[np.argmin(np.abs(M.kpos - i))]
                guess = slot + int(M.shift_at[k])
                best = min(cands, key=lambda c: abs(c - guess)) if cands else None
                if best is None or abs(best - guess) > 0x200:
                    raise SystemExit(f'slot {slot:08X} (holds {old:08X} -> {nv:08X}): not found; candidates '
                                     + ', '.join(f'{c:08X}' for c in cands[:8]))
                ns = best
        log(f'  {"slot of " + sym:28} {slot:08X} -> {ns:08X}  [holds {nv:08X}; {len(cands)} word(s) hold it]')
        N['pointers'][ns] = (nv, sym)
    N['_window'] = None
    return N, code, data, rel


def main():
    import build_jojoba as J
    old, new = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read()
    G = J.GAMES[sys.argv[3]]
    M = Map(old, new)
    log = print
    print(f'anchored words: {int(M.known.sum())} of {len(M.known)}; addresses with pointer pairs: {len(M.votes)}')
    N, code, data, rel = map_game(M, G, log)
    del N['_window']
    # the window table: its row 7 is found by its contents
    row = bytes(struct.pack('>9h', *J.WINDOW_ROW7_STOCK))
    hits = [BASE + i for i in range(0, len(new) - 18, 2) if new[i:i + 18] == row]
    exp = M.by_shift((G['window_row7']) & ~3)
    if len(hits) != 1:
        hits = [h for h in hits if exp is not None and h == exp + (G['window_row7'] & 3)] or hits
    if len(hits) != 1:
        raise SystemExit(f'window row 7: {len(hits)} places hold it')
    print(f'  {"window row 7":28} {G["window_row7"]:08X} -> {hits[0]:08X}  [by its contents]')
    N['window_row7'] = hits[0]
    N['mem_halt'] = code(G['mem_halt'], 'memory check halt')
    H = {}
    CODE = ('CAMERA', 'SCROLL_PUBLISH', 'SCROLL_RESET', 'SET_MODE', 'PRINT_EN', 'PRINT_JP', 'EE_LOAD', 'SELECT_OBJ')
    for k, v in G['header'].items():
        if k in CODE:
            H[k] = code(v, k)
        elif k in ('CFG_WIDE', 'CFG_SNAP', 'EE_WIDE'):
            continue
        else:
            H[k] = data(v, k)
    for k in ('CFG_WIDE', 'CFG_SNAP', 'EE_WIDE'):       # bytes of the settings block the game has no use for:
        H[k] = rel(G['header'][k], k, G['header']['REGION'], H['REGION'])   # at their distance from REGION
    N['header'] = H
    m = G['menu']
    if m:
        Mn = dict(regions=m['regions'], items=m['items'])
        ram0 = m['en_exit_ram']
        nram0 = data(ram0, 'menu: en_exit (RAM)')
        rom0 = ram0 + m['data_rom']
        # the ROM image of the initialised data: found by the stretch it lies in
        nrom0 = M.by_shift(rom0 & ~3)
        if nrom0 is not None:
            nrom0 += rom0 & 3
            print(f'  {"menu: data image":28} {rom0:08X} -> {nrom0:08X}  [shift]')
        else:
            # the RAM data grew, so its ROM image did not move as a block: find the table by what it holds, one
            # pointer to the English EXIT label per region
            words = struct.unpack_from(f'>{m["regions"]}I', old, rom0 - BASE)
            if set(words) != {m['en_exit']}:
                raise SystemExit(f'menu: the ROM image at {rom0:08X} does not hold {m["regions"]} x {m["en_exit"]:08X}')
            ne, why = M.data(m['en_exit'])
            want = struct.pack('>I', ne) * m['regions']
            hits = [BASE + i for i in range(rom0 & 3, len(new) - len(want), 4) if new[i:i + len(want)] == want]
            # a longer run of the same pointer holds the table at its start only if it is exactly this long
            hits = [h for h in hits if new[h - BASE - 4:h - BASE] != want[:4]]
            if len(hits) != 1:
                raise SystemExit(f'menu: {len(hits)} places hold {m["regions"]} x {ne:08X}')
            nrom0 = hits[0]
            print(f'  {"menu: data image":28} {rom0:08X} -> {nrom0:08X}  [by its contents: {m["regions"]} x {ne:08X}]')
        Mn['data_rom'] = nrom0 - nram0
        for k in ('ids_ram', 'change_ram', 'draw_ram', 'selectable_ram'):
            Mn[k] = rel(m[k], 'menu: ' + k, ram0, nram0)
        Mn['en_exit_ram'] = nram0
        for k in ('last', 'ids', 'en_exit', 'cur_en', 'cur_jp', 'jp_exit'):
            v, nv, tot = M.by_votes(m[k])
            s = M.by_shift(m[k] & ~3)
            s = None if s is None else s + (m[k] & 3)
            if s is None and not (v is not None and nv * 2 > tot):
                raise SystemExit(f'menu {k} {m[k]:08X}: no evidence')
            x = s if s is not None else v
            if v is not None and nv * 2 > tot and v != x:
                raise SystemExit(f'menu {k} {m[k]:08X}: stretch says {x:08X}, pointers {v:08X}')
            print(f'  {"menu: " + k:28} {m[k]:08X} -> {x:08X}  [{"shift" if s is not None else ""}'
                  f'{" ptr:%d/%d" % (nv, tot) if v == x else ""}]')
            Mn[k] = x
        lo, hi = m['jp_text']
        s = M.by_shift(lo & ~3)
        if s is None:
            raise SystemExit('menu jp_text: not in an unchanged stretch')
        s += lo & 3
        if new[s - BASE:s - BASE + hi - lo] != old[lo - BASE:hi - BASE]:
            raise SystemExit('menu jp_text: the text differs')
        print(f'  {"menu: jp_text":28} {lo:08X} -> {s:08X}  [shift; {hi - lo} bytes identical]')
        Mn['jp_text'] = (s, s + hi - lo)
        # the literals: each is the word that holds the mapped value, in the mapped place of the code around it
        val = {'last': Mn['last'], 'ids': Mn['ids_ram'], 'change': Mn['change_ram'], 'draw': Mn['draw_ram'],
               'en_exit': Mn['en_exit_ram'], 'cur_en': Mn['cur_en'], 'cur_jp': Mn['cur_jp'], 'jp_text': Mn['jp_text'][0]}
        Mn['literals'] = {}
        for lit, (oldv, name) in m['literals'].items():
            nv = val[name]
            cands = np.nonzero(M.bw == nv)[0] * 4 + BASE
            i = (lit - BASE) // 4
            k = M.kpos[np.argmin(np.abs(M.kpos - i))]
            guess = lit + int(M.shift_at[k])
            best = min((int(c) for c in cands), key=lambda c: abs(c - guess), default=None)
            if best is None or abs(best - guess) > 0x100:
                raise SystemExit(f'menu literal {lit:08X} ({name}, {oldv:08X} -> {nv:08X}): not near {guess:08X}')
            print(f'  {"menu literal " + name:28} {lit:08X} -> {best:08X}  [holds {nv:08X}; expected near {guess:08X}]')
            if best in Mn['literals']:
                raise SystemExit(f'menu literal {best:08X} taken twice')
            Mn['literals'][best] = (nv, name)
        lit, oldv = m['boot_load']
        nv = H['EE_LOAD']
        if oldv != G['header']['EE_LOAD']:
            raise SystemExit('boot_load does not hold EE_LOAD')
        cands = np.nonzero(M.bw == nv)[0] * 4 + BASE
        i = (lit - BASE) // 4
        k = M.kpos[np.argmin(np.abs(M.kpos - i))]
        guess = lit + int(M.shift_at[k])
        best = min((int(c) for c in cands), key=lambda c: abs(c - guess))
        if abs(best - guess) > 0x100:
            raise SystemExit(f'boot_load literal: not near {guess:08X}')
        print(f'  {"menu: boot_load literal":28} {lit:08X} -> {best:08X}  [holds {nv:08X}]')
        Mn['boot_load'] = (best, nv)
        N['menu'] = Mn
    else:
        N['menu'] = None
    name = sys.argv[4] if len(sys.argv) > 4 else sys.argv[3] + '_new'
    print(f'\n# GAMES[{name!r}], mapped from {sys.argv[3]} by tools/revmap.py')

    class Hex(int):
        def __repr__(self):
            return f'0x{int(self):08X}' if int(self) > 0xFFFF else str(int(self))

    def hexed(x):
        if isinstance(x, bool):
            return x
        if isinstance(x, int):
            return Hex(x)
        if isinstance(x, dict):
            return {hexed(k): hexed(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return type(x)(hexed(v) for v in x)
        return x
    print(f'{name!r}: ' + pprint.pformat(hexed(N), width=118, sort_dicts=False) + ',')


if __name__ == '__main__':
    main()
