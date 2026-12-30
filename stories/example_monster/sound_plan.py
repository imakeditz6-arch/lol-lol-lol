import sys; sys.path.insert(0, 'scripts'); from soundkit import *
s = Sound('example_monster'); s.bed(['wind1'], -30); s.music('m_insistent', -25)
s.knock(s.w(0, 1), 1); s.roar(s.w(2) + .9, 'giant', -13); s.run(s.w(3), s.e(3), -23); s.stomp([s.w(3), s.w(3) + .5, s.w(3) + 1.0]); s.endcard(4); s.save()
