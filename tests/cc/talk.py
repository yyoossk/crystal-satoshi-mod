def talk_obj(b, idx=0, tries=40):
    for t in range(tries):
        op = bot._objpos(b); ox, oy = op[idx]
        (_, px, py) = b.where()
        dx, dy = ox - px, oy - py
        if abs(dx) + abs(dy) == 1:
            d = {(0,-1):'U',(0,1):'D',(-1,0):'L',(1,0):'R'}[(dx,dy)]
            b.face(d); b.wait(2); b.press('A', 40)
            if b.textbox(): return True
        else:
            for nx, ny in ((ox, oy+1), (ox-1, oy), (ox+1, oy), (ox, oy-1)):
                try:
                    b.goto(nx, ny, tries=4)
                except Exception: pass
                (_, px, py) = b.where()
                if (px, py) == (nx, ny): break
        b.wait(10)
    return False
