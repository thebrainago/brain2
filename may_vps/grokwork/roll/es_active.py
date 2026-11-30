# -*- coding: utf-8 -*-
"""es_active.py - XSD-8 28/11/2026; 29/11 t193u: uy quyen cho idx_active (hop dong theo idx_front, feed-first, Sierra du phong)."""
import sys
sys.path.insert(0, r"C:\GrokWork\roll")
import idx_active as _IA
def scid(sym=None): return _IA.scid("ES", sym)
if __name__ == "__main__": print(scid())