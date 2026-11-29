import re
p = "src/pet.py"
s = open(p, encoding="utf-8").read()

# 1) 到达文件笑完 -> 指文件：叮的一声
s = s.replace("""        elif st == "laugh_at_file":
            if t > 1.9:
                self.set_state("point_ask")""",
"""        elif st == "laugh_at_file":
            if t > 2.1:
                self.set_state("point_ask")
                play_sound("ding.wav")""")

# 2) 张嘴 -> 咀嚼：吃东西的声音
s = s.replace("""        elif st == "eat_open":
            if t > 0.7:
                self.set_state("chew")""",
"""        elif st == "eat_open":
            if t > 0.7:
                self.set_state("chew")
                play_sound("chomp.wav")""")

# 3) 起跳飞出：破空声
s = s.replace("""                if not self.away_air:
                    self.away_air = True""",
"""                if not self.away_air:
                    self.away_air = True
                    play_sound("whoosh.wav")""")

# 4) 走路脚步：每 0.62 秒一声
s = s.replace("""            arrived = self.move_feet(self.walk_target, spd * dt)""",
"""            if int(t / 0.62) != getattr(self, "_step_beat", -1):
                self._step_beat = int(t / 0.62)
                play_sound("step.wav")
            arrived = self.move_feet(self.walk_target, spd * dt)""")

# 5) 笑的时间拉长一点，笑声播得完
s = s.replace("""        elif st == "laugh2":
            if t > 2.0:""", """        elif st == "laugh2":
            if t > 2.6:""")
open(p, "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("patched ok")
