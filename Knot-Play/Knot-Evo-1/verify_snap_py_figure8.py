"""Independent SnapPy identification of the terminal figure-eight closure.

Run from /home/user with plain Python and the local SnapPy dependencies:
  PYTHONPATH=/home/user/snappy_deps python3 verify_snap_py_figure8.py
"""
import snappy


def identify(word):
    link = snappy.Link(braid_closure=word)
    assert len(link.link_components) == 1, (word, link.link_components)
    manifold = link.exterior()
    names = [str(item) for item in manifold.identify()]
    return link, manifold, names


terminal = [-1, -2, 1, 1, -2, 1, 1, -2]
target = [1, -2, 1, -2]
terminal_link, terminal_manifold, terminal_names = identify(terminal)
target_link, target_manifold, target_names = identify(target)
print("TERMINAL_LINK", terminal_link)
print("TERMINAL_EXTERIOR", terminal_manifold)
print("TERMINAL_IDENTIFY", terminal_names)
print("TERMINAL_VOLUME", terminal_manifold.volume())
print("TARGET_LINK", target_link)
print("TARGET_EXTERIOR", target_manifold)
print("TARGET_IDENTIFY", target_names)
print("TARGET_VOLUME", target_manifold.volume())
assert "m004(0,0)" in terminal_names
assert "4_1(0,0)" in terminal_names
assert "m004(0,0)" in target_names
assert "4_1(0,0)" in target_names
assert abs(terminal_manifold.volume() - 2.02988321282) < 1e-9
print("SNAPPY_FIGURE8_CHECK_PASS")
