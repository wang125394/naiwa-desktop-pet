p = "src/pet.py"
s = open(p, encoding="utf-8").read()
s = s.replace("HAND_FX, HAND_FY = 0.259, 0.233", "HAND_FX, HAND_FY = 0.087, 0.590")
s = s.replace('self.point_k = max(0.55, min(1.0, want / max(1.0, tip_h)))',
              'self.point_k = max(0.48, min(1.0, want / max(1.0, tip_h)))')
s = s.replace('k = max(0.55, min(1.0, getattr(self, "point_k", 1.0)))',
              'k = max(0.48, min(1.0, getattr(self, "point_k", 1.0)))')
s = s.replace('k = max(0.55, min(1.0, getattr(self, "point_k", 1.0)))', 'k = max(0.48, min(1.0, getattr(self, "point_k", 1.0)))')
open(p, "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("ok")
