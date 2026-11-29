p = "src/pet.py"
s = open(p, encoding="utf-8").read()
s = s.replace("""            winsound.PlaySound(rpath("assets", name),
                               winsound.SND_FILENAME | winsound.SND_SYNC
                               | winsound.SND_NODEFAULT)""",
"""            # SND_SYNC 在 winsound 里没有这个常量（它就是默认的同步模式）
            winsound.PlaySound(rpath("assets", name),
                               winsound.SND_FILENAME | winsound.SND_NODEFAULT)""")
s = s.replace('if t > 2.1:\n                self.set_state("point_ask")',
              'if t > 3.0:\n                self.set_state("point_ask")')
s = s.replace('        elif st == "laugh2":\n            if t > 2.6:',
              '        elif st == "laugh2":\n            if t > 3.2:')
open(p, "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("ok")
