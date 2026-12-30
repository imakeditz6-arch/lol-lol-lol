import sys; sys.path.insert(0, 'scripts'); from soundkit import *
s = Sound('example_forest'); s.night(); s.bed(['wind2'], -33); s.music('m_insistent', -27)
s.steps([.2, .75, 1.3], -22); s.S(s.w(2, 1), 'whoosh_slow', -20, big=.3); s.roar(s.w(2) + .8, 'beast', -13); s.S(s.e(1) + .1, 'snap', -20, rev=.4); s.endcard(3); s.save()
