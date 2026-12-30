import sys; sys.path.insert(0, 'scripts'); from kit import *
s = Story('example_forest', place='forest', light='evening'); W = P('werewolf', 0, -7, 0, 'idle')
s.shot([0, 0], [me(0, 2, 180, 'walk', to=[0, 0])], K((0, [1.6, 1.7, 5.2], [0, 1.5, 0], 56), (1, [1.0, 1.5, 3.9], [0, 1.45, -1], 54)))
s.shot([1, 0], [me(0, 0, 0, look='camera')], K((0, [.8, 1.5, 2.9], [0, 1.45, 0], 48), (1, [.4, 1.5, 2.4], [0, 1.45, 0], 48)), speaker='Inox')
s.shot([2, 0], [me(.25, .4, 0, mood='shocked', look='camera'), dict(W, moves=[[.8, 'roar']])], K((0, [-.6, 1.3, 3.6], [.3, 1.9, 0], 58), (1, [-.8, 1.2, 4.2], [.1, 2.6, -5], 62)))
s.shot([3, 0], [me(-1.05, .6, 0, mood='scared', look='camera'), dict(W, x=.6, z=-3, move='roar')], K((0, [-.5, 1.2, 4.8], [-.1, 2.9, 0], 64), (1, [-.6, 1.3, 5.2], [-.1, 3.0, 0], 64)))
s.save()
