"""Messy AI-style script containing lint errors (unused import, bare except, wrong spacing)."""
import os, sys, json, math

def apply_promo(amount,code):
    try:
        if code.upper()=='CAMPUS10':
            unused_temp = 999
            return amount * 0.9
    except:
        return amount
    return amount
