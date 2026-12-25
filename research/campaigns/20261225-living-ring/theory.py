"""theory.py : when does the chemistry inside soap beat, by numbers only? Inside soap (th = 1): X' = k(A - (1 + kp/tau) X - B X + X^2 Y), Y' = k(B X - X^2 Y). Steady X = A/(1+s), s = kp/tau. Beats start where B > 1 + s + X^2 (foods held). In the even white th is about .04: s is the same (kp th against tau th), so the line there is 1 + s + (A/(1+s))^2."""
import numpy as np
for kp in (.03, .04, .05):
    s = kp / .2; print("kp", kp, "line for B: even white with A=1: %.2f" % (1 + s + 1 / (1 + s) ** 2), "| inside soap at A = .3 .4 .5 .6:", [round(1 + s + (A / (1 + s)) ** 2, 2) for A in (.3, .4, .5, .6)])
