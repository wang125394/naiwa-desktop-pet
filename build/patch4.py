p = "src/pet.py"
s = open(p, encoding="utf-8").read()

# 1) 走过去：慢慢走
s = s.replace('spd = max(200.0, min(900.0, dist / 2.6))',
              'spd = max(105.0, min(300.0, dist / 6.5))')
# 2) 逃跑：慢一点点
s = s.replace('self.feet = QPointF(self.feet.x() + 620.0 * dt, self.feet.y())',
              'self.feet = QPointF(self.feet.x() + 380.0 * dt, self.feet.y())')
s = s.replace('self.away_vx = 980.0', 'self.away_vx = 640.0')
s = s.replace('self.away_vy = -900.0', 'self.away_vy = -620.0')
s = s.replace('self.away_vy += 1100.0 * dt', 'self.away_vy += 820.0 * dt')

# 3) 指文件：按高度差下蹲 + 侧身
s = s.replace("""        elif st == "point_ask":
            key = "point"
            rot = -3.0 + math.sin(t * 5.0) * 1.6
            bob = math.sin(t * 3.0) * self.H * 0.005""",
"""        elif st == "point_ask":
            key = "point"
            k = max(0.55, min(1.0, getattr(self, "point_k", 1.0)))
            sy = k
            sx = 1.0 + (1.0 - k) * 0.30
            lean = getattr(self, "point_lean", 0.0)
            rot = lean + math.sin(t * 5.0) * 1.2
            bob = math.sin(t * 3.0) * self.H * 0.005""")
open(p, "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("ok")
