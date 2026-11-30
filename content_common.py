#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared helpers for generating the Optimal Transport Atlas data."""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")

def B(bid, p="相关章节"):
    return {"id": bid, "p": p}

def N(name, alias, plain, math, formula, how, books=None, deep="", sim="", label="核心表述"):
    return {
        "name": name,
        "alias": alias,
        "plain": plain,
        "math": math,
        "formula": formula,
        "how": how,
        "books": books or [],
        "deep": deep,
        "sim": sim,
        "label": label,
    }

def dump(branch):
    path = os.path.join(DATA, branch["id"] + ".json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(branch, f, ensure_ascii=False, indent=2)
    print("wrote", path, "nodes", len(branch["nodes"]))
