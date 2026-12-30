import sys; sys.path.insert(0, 'scripts'); from kit import *
s = Story('example_monster', light='evening'); T = P('cave_troll', 0, -9, 0, 'idle')
s.shot([0, 0], [me(0, 3, 180)], K((0, [2.6, 1.2, 7.5], [0, 1.6, 0], 54), (1, [1.2, 1.5, 5.4], [0, 1.7, 0], 50)))
s.shot([1, 0], [me(0, 3, 0, look='camera')], K((0, [.9, 1.5, 5.6], [0, 1.5, 3], 48), (1, [.4, 1.5, 5.0], [0, 1.5, 3], 48)), speaker='Inox')
q = s.shot([2, 0], [me(1.2, 2, 0, mood='shocked', look='camera'), dict(T, moves=[[.9, 'roar']])], K((0, [2.2, 1.0, 6.4], [.4, 2.0, 0], 56), (1, [2.4, .8, 7.6], [0, 2.9, -6], 58)), fx=['dust'])
s.shot([3, 0], [me(.6, 9, 0, 'run', to=[.6, 13]), dict(T, z=1, to=[0, 6], move='walk')], K((0, [2.4, 1.4, 17], [0, 2.4, 4], 56), (1, [2.0, 1.0, 19], [0, 2.8, 8], 56)), puffs=[boom('smoke_04', .2, 0, .2, 3), boom('smoke_04', .9, .5, .2, 5)])
s.shot([4, 0], [me(-1.4, 6, 0, mood='scared', look='camera'), dict(T, z=0, move='roar')], K((0, [1.0, .9, 13.5], [-.2, 4.6, 0], 58), (1, [.2, 1.0, 14.2], [-.2, 4.7, 0], 58)))
s.save()
