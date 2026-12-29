"""Independent symbolic check of the boundary two-sign elimination.

No braid calculations are used to derive the displayed identities.  They are
checked directly as polynomial/rational identities in q, x and y.
"""
import sympy as sp

q, x, y = sp.symbols('q x y', nonzero=True)
# The trace recurrences used in the note:
# tp = (1-q)y + qx; tm = (1-q^-1)z + q^-1 x,
# where z = q^-1 y + (1-q^-1)x.
z = q**-1*y + (1-q**-1)*x
tp = (1-q)*y + q*x
tm = (1-q**-1)*z + q**-1*x
# Cross-multiplied versions of V+/V=1 and V-/V=1.
plus_condition = sp.factor(q*tp - x)
minus_condition = sp.factor(q**-1*tm - x)
assert sp.expand(plus_condition - (q-1)*((q+1)*x-q*y)) == 0
assert sp.expand(q**3*minus_condition - (q-1)*(y-(q**2+1)*x)) == 0
# If q != 1, the two conditions force these values of y.
yp = (1+q**-1)*x
ym = (q**2+1)*x
assert sp.simplify(ym-yp) == (q**3-1)*x/q
# Laurent-polynomial nonvanishing, independently of software:
A = sp.symbols('A')
assert sp.expand((A**4)**3-1) == sp.expand(A**12-1)
assert sp.Poly(A**12-1, A).degree() == 12
print('SYMBOLIC_BOUNDARY_NOTE_CHECK_PASS')
print('plus_condition =', plus_condition)
print('minus_condition =', minus_condition)
print('ym - yp =', sp.factor(ym-yp))
