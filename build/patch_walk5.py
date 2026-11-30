# -*- coding: utf-8 -*-
import io, re
p = r'src\pet.py'
s = io.open(p, encoding='utf-8').read()

# 1) 帧表
s = s.replace('''    "walk4a": "walk4a.png",''', '''    "walk5a": "walk5a.png",
    "walk5b": "walk5b.png",
    "walk4a": "walk4a.png",''', 1)

# 2) pose 分支：侧身朝左两帧 + 镜像决定方向
old = '''            if st == "walk_to_file":
                # 走向文件：正面 3/4 视角，两帧真换腿；往右走就从"右脚在前"那帧起，
                # 往左走从"左脚在前"那帧起，看着才是一步步往文件方向迈
                hz = 3.0
                idx = int(t * hz)
                if getattr(self, "walk_lean", 0.0) > 0:
                    idx += 1
                key = "walk4a" if idx % 2 == 0 else "walk4b"'''
new = '''            if st == "walk_to_file":
                # 走向文件：侧身朝左的三视图走姿，两帧真换腿（左脚一步、右脚一步）；
                # 文件在右边就整张镜像过去（侧视图镜像后还是侧视，脚的前后关系不变）
                hz = 3.1
                key = "walk5a" if int(t * hz) % 2 == 0 else "walk5b"'''
assert old in s
s = s.replace(old, new, 1)

# 3) 走的时候不倾斜，保持直立
old2 = '''                bob = -abs(math.sin(ph * math.pi)) * self.H * 0.004
                rot = getattr(self, "walk_lean", 0.0) + math.sin(ph * math.pi) * 0.8'''
new2 = '''                bob = -abs(math.sin(ph * math.pi)) * self.H * 0.004
                rot = 0.0'''
assert old2 in s
s = s.replace(old2, new2, 1)

# 4) 落地补偿
old3 = '''        elif key == "walk4a":
            low_fix = self.draw_h * (-0.0228)
        elif key == "walk4b":
            low_fix = self.draw_h * (-0.0184)'''
new3 = '''        elif key == "walk4a":
            low_fix = self.draw_h * (-0.0228)
        elif key == "walk4b":
            low_fix = self.draw_h * (-0.0184)
        elif key == "walk5a":
            low_fix = self.draw_h * (-0.0200)
        elif key == "walk5b":
            low_fix = self.draw_h * (-0.0173)'''
assert old3 in s
s = s.replace(old3, new3, 1)

# 5) 不画身体投影重影
s = s.replace('"walk3a", "walk3b", "walk4a", "walk4b", "poop")',
              '"walk3a", "walk3b", "walk4a", "walk4b", "walk5a", "walk5b", "poop")', 1)

# 6) step 里用镜像表示方向
old4 = '''                    # 不整帧镜像（镜像会让两只脚的前后关系反过来），改用身体朝目标倾斜
                    self.walk_lean = 9.0 if vx > 0 else -9.0
                    self.mirror = False'''
new4 = '''                    # 朝右走就镜像（侧视图镜像后仍是侧视，腿的前后关系不变），朝左走用原图
                    self.mirror = vx > 0'''
assert old4 in s
s = s.replace(old4, new4, 1)

io.open(p, 'w', encoding='utf-8').write(s)
print('patched')
