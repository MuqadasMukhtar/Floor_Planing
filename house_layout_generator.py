"""
🏠 DREAM HOME ARCHITECT — Floor Plan Studio
All content fits on ONE screen, no scrolling needed.
Run: python house_layout_generator.py
"""

import tkinter as tk
from tkinter import messagebox
import math, random
from dataclasses import dataclass, field
from typing import List, Optional

UI = {
    "page_bg":     "#F0F4F8",
    "header_bg":   "#1A2740",
    "white":       "#FFFFFF",
    "card_bg":     "#FFFFFF",
    "card_border": "#D0DAE8",
    "sidebar_bg":  "#1A2740",
    "form_bg":     "#FFFFFF",
    "text_dark":   "#1A2740",
    "text_body":   "#2C3E5A",
    "text_muted":  "#6B7E99",
    "text_white":  "#FFFFFF",
    "gold":        "#C8962A",
    "gold_light":  "#F0C040",
    "teal":        "#0F9E82",
    "blue":        "#2563EB",
    "input_bg":    "#F7F9FC",
    "input_border":"#C0CEDF",
    "input_focus": "#2563EB",
    "input_text":  "#1A2740",
    "input_hint":  "#9AAABB",
    "btn_gold":    "#C8962A",
    "btn_teal":    "#0F9E82",
    "btn_blue":    "#2563EB",
    "btn_sec":     "#EFF3F8",
    "btn_sec_fg":  "#2C3E5A",
    "step_done":   "#0F9E82",
    "step_active": "#C8962A",
    "step_todo":   "#D0DAE8",
    "step_line":   "#D0DAE8",
    "fp_paper":    "#FAFAF5",
    "fp_grid":     "#E8E4D8",
    "fp_wall":     "#C8621A",
    "fp_wall2":    "#8B4010",
    "fp_pillar":   "#27AE60",
    "fp_pillar2":  "#1A7A40",
    "fp_door_arc": "#E74C9A",
    "fp_door_line":"#C0398A",
    "fp_window":   "#5BA8D4",
    "fp_ots":      "#D4EDDA",
    "fp_compass":  "#486581",
    "fp_text":     "#111111",
    "error":       "#D94060",
    "sel_border":  "#0F9E82",
}

ROOM_BG = {
    "bedroom":        "#EBF3FB",
    "master_bedroom": "#D6EAF8",
    "kitchen":        "#FEF9E7",
    "bathroom":       "#E8F8F0",
    "toilet":         "#E8F8F0",
    "living":         "#F3EEF8",
    "tv_lounge":      "#F3EEF8",
    "dining":         "#FEF5E7",
    "porch":          "#FFFBEE",
    "stair":          "#F2F2F2",
    "ots":            "#E8F8F0",
    "store":          "#F8F8F8",
    "garage":         "#F0F0F0",
}

@dataclass
class UserProfile:
    name: str=""; age: str=""; address: str=""; phone: str=""

@dataclass
class HouseSpec:
    width:float=40; depth:float=40
    n_bed:int=2; n_master:int=1; n_bath:int=2; n_kit:int=1
    n_tv:int=1; n_dining:int=1; n_study:int=0; n_store:int=0; n_garage:int=0

@dataclass
class Cell:
    key:str; label:str; col:int; row:int
    cspan:int=1; rspan:int=1; bg:str="#FFF"
    doors:List[str]=field(default_factory=list)
    windows:List[str]=field(default_factory=list)
    special:str=""

@dataclass
class FloorPlan:
    name:str; tag:str; cols:List[float]; rows:List[float]
    cells:List[Cell]; style:str="classic"

# ═══════════════════════════════════════════════════════════
#  DYNAMIC LAYOUT GENERATOR  (FIXED — responds to spec)
# ═══════════════════════════════════════════════════════════

def make_plans(spec: HouseSpec) -> List[FloorPlan]:
    return [_classic(spec), _open(spec), _courtyard(spec)]


def _room_pool(s):
    """Build ordered list of (key, label, bg, doors, windows, special) from spec."""
    rooms = []
    for i in range(max(0, s.n_master)):
        rooms.append((f"mb{i}", "M.BEDROOM", ROOM_BG["master_bedroom"], ["N","W"], ["S","E"], ""))
    for i in range(max(0, s.n_bed)):
        rooms.append((f"bd{i}", "BEDROOM",   ROOM_BG["bedroom"],        ["E"],     ["N","W"], ""))
    for i in range(max(0, s.n_bath)):
        rooms.append((f"bh{i}", "BATHROOM",  ROOM_BG["bathroom"],       ["W"],     ["E"],     ""))
    for i in range(max(0, s.n_kit)):
        rooms.append((f"kt{i}", "KITCHEN",   ROOM_BG["kitchen"],        ["S"],     ["N"],     "ots" if i==0 else ""))
    for i in range(max(0, s.n_tv)):
        rooms.append((f"tv{i}", "TV LOUNGE", ROOM_BG["tv_lounge"],      ["N","S"], [],        ""))
    for i in range(max(0, s.n_dining)):
        rooms.append((f"dn{i}", "DINING",    ROOM_BG["dining"],         ["N","W"], ["S"],     ""))
    for i in range(max(0, s.n_study)):
        rooms.append((f"sy{i}", "STUDY",     ROOM_BG["bedroom"],        ["S"],     ["N","E"], ""))
    for i in range(max(0, s.n_store)):
        rooms.append((f"sr{i}", "STORE",     ROOM_BG["store"],          ["E"],     ["S"],     ""))
    for i in range(max(0, s.n_garage)):
        rooms.append((f"gr{i}", "GARAGE",    ROOM_BG["garage"],         ["S"],     [],        ""))
    return rooms


def _even_cols(n, total):
    base = round(total / n, 1)
    cols = [base] * n
    cols[-1] = round(total - sum(cols[:-1]), 1)
    return cols


def _classic(s):
    """Classic grid — rooms fill rows top-to-bottom, porch always on last row."""
    w, h = s.width, s.depth
    rooms = _room_pool(s)
    total = len(rooms)

    n_cols = max(2, min(4, math.ceil(math.sqrt(max(total, 1)))))
    n_inner = max(1, math.ceil(total / n_cols))   # content rows
    n_rows  = n_inner + 1                          # +1 porch row

    col_w = _even_cols(n_cols, w)
    ph    = min(8, round(h * .18, 1))
    rh    = round((h - ph) / n_inner, 1)
    row_h = [rh] * n_inner + [ph]

    C = lambda **k: Cell(**k)
    cells = []
    idx = 0
    for r in range(n_inner):
        for c in range(n_cols):
            if idx < total:
                key,lbl,bg,doors,wins,spec = rooms[idx]
                cells.append(C(key=f"{key}_{r}{c}", label=lbl,
                               col=c, row=r, bg=bg,
                               doors=doors, windows=wins, special=spec))
                idx += 1
            else:
                cells.append(C(key=f"lv_{r}{c}", label="LIVING",
                               col=c, row=r, bg=ROOM_BG["living"],
                               doors=["N","S","E","W"]))

    # Porch row
    pr = n_rows - 1
    ps = max(1, n_cols // 2)
    pc = (n_cols - ps) // 2
    if pc > 0:
        cells.append(C(key="stair", label="STAIR", col=0, row=pr,
                       bg=ROOM_BG["stair"], special="stair"))
    cells.append(C(key="porch", label="PORCH", col=pc, row=pr,
                   cspan=ps, bg=ROOM_BG["porch"], special="porch"))
    rem_col = pc + ps
    if rem_col < n_cols:
        cells.append(C(key="store_p", label="STORE", col=rem_col, row=pr,
                       bg=ROOM_BG["store"], doors=["N"]))

    n_rooms = s.n_bed + s.n_master + s.n_bath + s.n_kit + s.n_tv + s.n_dining + s.n_study + s.n_store + s.n_garage
    return FloorPlan("Plan A", f"Classic Grid  ·  {n_rooms} rooms", col_w, row_h, cells, "classic")


def _open(s):
    """Open-concept — bedrooms on sides, shared living/kitchen in centre."""
    w, h = s.width, s.depth

    bed_pool  = [(f"mb{i}","M.BEDROOM",ROOM_BG["master_bedroom"]) for i in range(max(0,s.n_master))]
    bed_pool += [(f"bd{i}","BEDROOM",  ROOM_BG["bedroom"])        for i in range(max(0,s.n_bed))]
    bath_pool = [(f"bh{i}","BATHROOM", ROOM_BG["bathroom"])       for i in range(max(0,s.n_bath))]

    def pick(pool, idx, fallback_lbl="LIVING", fallback_bg=ROOM_BG["living"]):
        return pool[idx] if idx < len(pool) else (f"fb_{idx}", fallback_lbl, fallback_bg)

    n_cols = 4
    col_w  = _even_cols(n_cols, w)
    ph     = min(8, round(h * .18, 1))
    rT     = round((h - ph) * .42, 1)
    rM     = round(h - ph - rT, 1)
    row_h  = [rT, rM, ph]

    C = lambda **k: Cell(**k)
    cells = []

    # TOP ROW
    k,l,bg = pick(bed_pool, 0)
    cells.append(C(key=k, label=l, col=0, row=0, bg=bg, doors=["S"], windows=["N","W"]))

    kit_lbl = "KITCHEN" + (" + DINING" if s.n_dining > 0 else "")
    cells.append(C(key="kt0", label=kit_lbl, col=1, row=0, cspan=2,
                   bg=ROOM_BG["kitchen"], doors=["S"], windows=["N"], special="ots"))

    k,l,bg = pick(bed_pool, 1)
    cells.append(C(key=f"{k}_tr", label=l, col=3, row=0, bg=bg, doors=["S"], windows=["N","E"]))

    # MIDDLE ROW
    k,l,bg = pick(bath_pool, 0)
    cells.append(C(key=k, label=l, col=0, row=1, bg=bg, doors=["E"], windows=["W"]))

    living_lbl = "LIVING / DINING" if s.n_dining > 0 else "LIVING"
    cells.append(C(key="lv_dn", label=living_lbl, col=1, row=1, cspan=2,
                   bg=ROOM_BG["living"], doors=["N","S","E","W"]))

    if len(bed_pool) > 2:
        k,l,bg = pick(bed_pool, 2)
    elif s.n_tv > 0:
        k,l,bg = "tv0","TV LOUNGE",ROOM_BG["tv_lounge"]
    else:
        k,l,bg = pick(bath_pool, 1)
    cells.append(C(key=f"{k}_mr", label=l, col=3, row=1, bg=bg, doors=["W"], windows=["E","S"]))

    # PORCH ROW
    left_lbl = "GARAGE" if s.n_garage > 0 else "STORE"
    left_bg  = ROOM_BG["garage"] if s.n_garage > 0 else ROOM_BG["store"]
    cells.append(C(key="gr_sr", label=left_lbl, col=0, row=2, bg=left_bg, doors=["E"], windows=["S"]))
    cells.append(C(key="porch", label="PORCH", col=1, row=2, cspan=2,
                   bg=ROOM_BG["porch"], special="porch"))

    if len(bath_pool) > 1:
        k,l,bg = pick(bath_pool, 1)
    elif len(bed_pool) > 3:
        k,l,bg = pick(bed_pool, 3)
    else:
        k,l,bg = "bh_ex","BATHROOM",ROOM_BG["bathroom"]
    cells.append(C(key=f"{k}_br", label=l, col=3, row=2, bg=bg, doors=["W"], windows=["E","S"]))

    n_rooms = s.n_bed + s.n_master + s.n_bath + s.n_kit + s.n_tv + s.n_dining + s.n_study + s.n_store + s.n_garage
    return FloorPlan("Plan B", f"Open Concept  ·  {n_rooms} rooms", col_w, row_h, cells, "open")


def _courtyard(s):
    """Courtyard — 3×3 grid, centre cell is always the open-to-sky courtyard."""
    w, h = s.width, s.depth

    bed_pool  = [(f"mb{i}","M.BEDROOM",ROOM_BG["master_bedroom"]) for i in range(max(0,s.n_master))]
    bed_pool += [(f"bd{i}","BEDROOM",  ROOM_BG["bedroom"])        for i in range(max(0,s.n_bed))]
    bath_pool = [(f"bh{i}","BATHROOM", ROOM_BG["bathroom"])       for i in range(max(0,s.n_bath))]

    def pick_bed(idx):
        return bed_pool[idx] if idx < len(bed_pool) else (f"lv_{idx}","LIVING",ROOM_BG["living"])
    def pick_bath(idx):
        return bath_pool[idx] if idx < len(bath_pool) else (f"bh_ex{idx}","BATHROOM",ROOM_BG["bathroom"])

    col_w = _even_cols(3, w)
    row_h = _even_cols(3, h)

    C = lambda **k: Cell(**k)
    cells = []

    # TOP ROW
    k,l,bg = pick_bed(0)
    cells.append(C(key=k, label=l, col=0, row=0, bg=bg, doors=["E","S"], windows=["N","W"]))

    kit_lbl = "KITCHEN + DINING" if s.n_dining > 0 else "KITCHEN"
    cells.append(C(key="kt0", label=kit_lbl, col=1, row=0,
                   bg=ROOM_BG["kitchen"], doors=["S"], windows=["N"], special="ots"))

    k,l,bg = pick_bed(1)
    cells.append(C(key=f"{k}_t", label=l, col=2, row=0, bg=bg, doors=["W","S"], windows=["N","E"]))

    # MIDDLE ROW — courtyard centre
    if s.n_study > 0:
        cells.append(C(key="sy0", label="STUDY", col=0, row=1,
                       bg=ROOM_BG["bedroom"], doors=["E"], windows=["W"]))
    elif s.n_store > 0:
        cells.append(C(key="sr0", label="STORE", col=0, row=1,
                       bg=ROOM_BG["store"], doors=["E"], windows=["W"]))
    else:
        cells.append(C(key="stair", label="STAIR", col=0, row=1,
                       bg=ROOM_BG["stair"], special="stair"))

    cells.append(C(key="ots", label="", col=1, row=1,
                   bg=ROOM_BG["ots"], special="ots_large"))

    k,l,bg = pick_bath(0)
    cells.append(C(key=k, label=l, col=2, row=1, bg=bg, doors=["W"], windows=["E"]))

    # BOTTOM ROW
    k,l,bg = pick_bed(2) if len(bed_pool)>2 else pick_bed(0)
    cells.append(C(key=f"{k}_b", label=l, col=0, row=2, bg=bg, doors=["N","E"], windows=["S","W"]))

    cells.append(C(key="porch", label="PORCH", col=1, row=2,
                   bg=ROOM_BG["porch"], special="porch"))

    if s.n_tv > 0:
        cells.append(C(key="tv0", label="TV LOUNGE", col=2, row=2,
                       bg=ROOM_BG["tv_lounge"], doors=["N","W"], windows=["S","E"]))
    elif s.n_garage > 0:
        cells.append(C(key="gr0", label="GARAGE", col=2, row=2,
                       bg=ROOM_BG["garage"], doors=["N"], windows=["E"]))
    else:
        k,l,bg = pick_bath(1)
        cells.append(C(key=f"{k}_b", label=l, col=2, row=2,
                       bg=bg, doors=["N","W"], windows=["S","E"]))

    n_rooms = s.n_bed + s.n_master + s.n_bath + s.n_kit + s.n_tv + s.n_dining + s.n_study + s.n_store + s.n_garage
    return FloorPlan("Plan C", f"Courtyard Style  ·  {n_rooms} rooms", col_w, row_h, cells, "courtyard")


# ═══════════════════════════════════════════════════════════
#  RENDERER
# ═══════════════════════════════════════════════════════════
class Renderer:
    W=13; PS=8

    def draw(self,canvas,plan,hw,hh,pad=44,selected=False,mini=False):
        c=canvas; c.delete("all")
        W=self.W if not mini else 7; PS=self.PS if not mini else 5
        cw=c.winfo_width() or (280 if mini else 600)
        ch=c.winfo_height() or (220 if mini else 480)
        tw=sum(plan.cols); th=sum(plan.rows)
        sc=min((cw-2*pad)/tw,(ch-2*pad)/th)
        ox=pad+(cw-2*pad-tw*sc)/2; oy=pad+(ch-2*pad-th*sc)/2
        fx=lambda f:ox+f*sc; fy=lambda f:oy+f*sc
        ce=[0]
        for v in plan.cols: ce.append(ce[-1]+v)
        re=[0]
        for v in plan.rows: re.append(re[-1]+v)

        c.create_rectangle(0,0,cw+4,ch+4,fill=UI["fp_paper"],outline="")
        if selected:
            for i in range(4,0,-1):
                c.create_rectangle(fx(0)-W-i*4,fy(0)-W-i*4,
                                   fx(tw)+W+i*4,fy(th)+W+i*4,
                                   outline=UI["sel_border"],width=2)

        step=4 if not mini else 10
        for gx in range(0,int(tw)+1,step):
            c.create_line(fx(gx),fy(0),fx(gx),fy(th),fill=UI["fp_grid"],width=1)
        for gy in range(0,int(th)+1,step):
            c.create_line(fx(0),fy(gy),fx(tw),fy(gy),fill=UI["fp_grid"],width=1)

        for cell in plan.cells:
            x0f=ce[cell.col]; x1f=ce[cell.col+cell.cspan]
            y0f=re[cell.row]; y1f=re[cell.row+cell.rspan]
            if cell.special=="upper_half": y1f=(y0f+y1f)/2
            elif cell.special=="lower_half": y0f=(y0f+y1f)/2
            cx0,cy0,cx1,cy1=fx(x0f),fy(y0f),fx(x1f),fy(y1f)
            c.create_rectangle(cx0+W,cy0+W,cx1-W,cy1-W,fill=cell.bg,outline="")
            if "ots" in cell.special:
                ip=W+5
                c.create_rectangle(cx0+ip,cy0+ip,cx1-ip,cy1-ip,
                                   fill=UI["fp_ots"],outline=UI["fp_wall"],
                                   width=2,dash=(5,3))
                if not mini:
                    c.create_text((cx0+cx1)/2,cy0+ip+14,text="O.T.S",
                                  font=("Arial",9,"bold"),fill="#1A7A40")
            if cell.special=="stair": self._stair(c,cx0+W,cy0+W,cx1-W,cy1-W,mini)
            if cell.special=="porch": self._porch(c,cx0+W,cy0+W,cx1-W,cy1-W)

            wopt=dict(fill=UI["fp_wall"],outline=UI["fp_wall2"],width=1)
            c.create_rectangle(cx0,cy0,cx1,cy0+W,**wopt)
            c.create_rectangle(cx0,cy1-W,cx1,cy1,**wopt)
            c.create_rectangle(cx0,cy0,cx0+W,cy1,**wopt)
            c.create_rectangle(cx1-W,cy0,cx1,cy1,**wopt)

            for s in cell.doors:   self._door(c,cx0,cy0,cx1,cy1,W,s)
            for s in cell.windows: self._win(c,cx0,cy0,cx1,cy1,W,s)

            if cell.special not in("ots","ots_large","stair","porch"):
                mx=(cx0+cx1)/2; my=(cy0+cy1)/2
                fs=max(7,min(10,int(sc*.80))) if not mini else max(5,int(sc*.55))
                c.create_text(mx,my-(7 if not mini else 3),text=cell.label,
                              font=("Arial",fs,"bold"),fill=UI["fp_text"],justify="center")
                if not mini:
                    rw=x1f-x0f; rh=y1f-y0f
                    if "half" in cell.special: rh/=2
                    c.create_text(mx,my+9,text=f"{rw:.0f}'×{rh:.0f}'",
                                  font=("Arial",max(6,fs-2)),fill="#666")
            elif cell.special=="porch" and not mini:
                rw=x1f-x0f; rh=y1f-y0f
                mx=(cx0+cx1)/2; my=(cy0+cy1)/2
                c.create_text(mx,my-7,text="PORCH",
                              font=("Arial",max(7,int(sc*.75)),"bold"),fill=UI["fp_text"])
                c.create_text(mx,my+8,text=f"{rw:.0f}'×{rh:.0f}'",
                              font=("Arial",max(6,int(sc*.55))),fill="#777")

        for ci in range(len(ce)):
            for ri in range(len(re)):
                px,py=fx(ce[ci]),fy(re[ri])
                c.create_rectangle(px-PS//2,py-PS//2,px+PS//2,py+PS//2,
                                   fill=UI["fp_pillar"],outline=UI["fp_pillar2"],width=1)

        c.create_rectangle(fx(0)-W//2,fy(0)-W//2,
                            fx(tw)+W//2,fy(th)+W//2,
                            outline=UI["fp_wall2"],width=3,fill="")
        if not mini:
            gx=fx(ce[1]+plan.cols[1]/2) if len(plan.cols)>1 else fx(tw/2)
            gy=fy(th)-W//2
            c.create_rectangle(gx-30,gy-12,gx+30,gy+2,fill="#E67E22",outline=UI["fp_wall2"],width=1)
            c.create_text(gx,gy-5,text="MAIN GATE",font=("Arial",7,"bold"),fill="white")
            fs_c=max(8,int(sc*.85))
            ctx=(fx(0)+fx(tw))/2; cty=(fy(0)+fy(th))/2
            c.create_text(ctx,fy(0)-28,text="EAST",font=("Arial",fs_c,"bold"),fill=UI["fp_compass"])
            c.create_text(ctx,fy(th)+28,text="WEST",font=("Arial",fs_c,"bold"),fill=UI["fp_compass"])
            c.create_text(fx(0)-28,cty,text="NORTH",font=("Arial",fs_c,"bold"),fill=UI["fp_compass"],angle=90)
            c.create_text(fx(tw)+28,cty,text="SOUTH",font=("Arial",fs_c,"bold"),fill=UI["fp_compass"],angle=270)
            ax,ay=fx(0)+18,fy(0)+18
            c.create_polygon(ax,ay-12,ax-5,ay+6,ax,ay+2,ax+5,ay+6,fill="#E74C3C",outline="")
            c.create_text(ax,ay+15,text="N",font=("Arial",8,"bold"),fill="#E74C3C")
            bft=5;bpx=bft*sc;bx=fx(0);by=fy(th)+34
            c.create_line(bx,by,bx+bpx,by,fill="#555",width=2)
            for xx in[bx,bx+bpx]: c.create_line(xx,by-4,xx,by+4,fill="#555",width=2)
            c.create_text(bx+bpx/2,by+11,text=f"{bft} ft",font=("Arial",7),fill="#555")

    def _door(self,c,x0,y0,x1,y1,W,side):
        dw=min(26,(x1-x0-2*W)*.42) if side in("N","S") else min(26,(y1-y0-2*W)*.42)
        ak=dict(outline=UI["fp_door_arc"],width=2,style="arc")
        lk=dict(fill=UI["fp_door_line"],width=2)
        if side=="S":
            mx=(x0+x1)/2; my=y1-W
            c.create_line(mx-dw/2,my,mx+dw/2,my,**lk)
            c.create_arc(mx-dw/2,my-dw,mx-dw/2+dw,my,start=0,extent=90,**ak)
        elif side=="N":
            mx=(x0+x1)/2; my=y0+W
            c.create_line(mx-dw/2,my,mx+dw/2,my,**lk)
            c.create_arc(mx-dw/2,my,mx-dw/2+dw,my+dw,start=90,extent=90,**ak)
        elif side=="E":
            my=(y0+y1)/2; mx=x1-W
            c.create_line(mx,my-dw/2,mx,my+dw/2,**lk)
            c.create_arc(mx-dw,my-dw/2,mx,my-dw/2+dw,start=270,extent=90,**ak)
        elif side=="W":
            my=(y0+y1)/2; mx=x0+W
            c.create_line(mx,my-dw/2,mx,my+dw/2,**lk)
            c.create_arc(mx,my-dw/2,mx+dw,my-dw/2+dw,start=180,extent=90,**ak)

    def _win(self,c,x0,y0,x1,y1,W,side):
        ww=min(20,(x1-x0-2*W)*.36); wh=W-3
        opt=dict(fill=UI["fp_window"],outline="#3A88C0",width=1)
        if side=="N": wx=(x0+x1)/2-ww/2; c.create_rectangle(wx,y0+1,wx+ww,y0+wh,**opt)
        elif side=="S": wx=(x0+x1)/2-ww/2; c.create_rectangle(wx,y1-wh-1,wx+ww,y1-1,**opt)
        elif side=="W": wy=(y0+y1)/2-ww/2; c.create_rectangle(x0+1,wy,x0+wh,wy+ww,**opt)
        elif side=="E": wy=(y0+y1)/2-ww/2; c.create_rectangle(x1-wh-1,wy,x1-1,wy+ww,**opt)

    def _stair(self,c,x0,y0,x1,y1,mini):
        steps=6 if not mini else 3
        sh=(y1-y0)/steps
        for i in range(steps+1): c.create_line(x0,y0+i*sh,x1,y0+i*sh,fill="#999",width=1)
        mx=(x0+x1)/2
        c.create_line(mx,y1-4,mx,y0+4,arrow=tk.LAST,fill="#666",width=1)
        if not mini: c.create_text(mx,(y0+y1)/2,text="STAIR",font=("Arial",7,"bold"),fill="#555")

    def _porch(self,c,x0,y0,x1,y1):
        for i in[1,2,3]: off=i*4; c.create_line(x0+off,y1-off,x1-off,y1-off,fill="#CCBBAA",width=1)


class StepBar(tk.Frame):
    STEPS=["Profile","House Details","View Plans","Summary"]
    def __init__(self,parent):
        super().__init__(parent,bg=UI["white"],
                         highlightthickness=1,highlightbackground=UI["card_border"])
        self._cur=0; self._circles=[]; self._labels=[]
        inner=tk.Frame(self,bg=UI["white"])
        inner.pack(fill="x",padx=40,pady=10)
        n=len(self.STEPS)
        for i,label in enumerate(self.STEPS):
            col=tk.Frame(inner,bg=UI["white"])
            col.pack(side="left",expand=True,fill="x")
            circ=tk.Label(col,text=str(i+1),width=3,font=("Segoe UI",10,"bold"),
                          bg=UI["step_todo"],fg=UI["text_muted"],relief="flat")
            circ.pack(anchor="center")
            lbl=tk.Label(col,text=label,font=("Segoe UI",9),fg=UI["text_muted"],bg=UI["white"])
            lbl.pack(anchor="center",pady=(3,0))
            self._circles.append(circ); self._labels.append(lbl)
            if i<n-1:
                sep=tk.Frame(inner,bg=UI["step_line"],height=2,width=60)
                sep.pack(side="left",anchor="center",padx=2)
                self._circles.append(None); self._labels.append(sep)

    def set_step(self,idx):
        self._cur=idx; real=0
        for i,circ in enumerate(self._circles):
            if circ is None: continue
            lbl=self._labels[i]
            if isinstance(lbl,tk.Frame):
                lbl.config(bg=UI["step_done"] if real<=idx else UI["step_line"])
                real+=1; continue
            if real<idx:
                circ.config(bg=UI["step_done"],fg="white",text="✓")
                lbl.config(fg=UI["step_done"],font=("Segoe UI",9,"bold"))
            elif real==idx:
                circ.config(bg=UI["step_active"],fg="white",text=str(real+1))
                lbl.config(fg=UI["step_active"],font=("Segoe UI",9,"bold"))
            else:
                circ.config(bg=UI["step_todo"],fg=UI["text_muted"],text=str(real+1))
                lbl.config(fg=UI["text_muted"],font=("Segoe UI",9))
            real+=1


class Field:
    def __init__(self,parent,label,hint):
        self.hint=hint
        f=tk.Frame(parent,bg=UI["form_bg"]); f.pack(fill="x",pady=5)
        tk.Label(f,text=label,font=("Segoe UI",8,"bold"),fg=UI["text_muted"],
                 bg=UI["form_bg"],anchor="w").pack(fill="x")
        self._wrap=tk.Frame(f,bg=UI["input_border"],bd=0); self._wrap.pack(fill="x",pady=(2,0))
        inner=tk.Frame(self._wrap,bg=UI["input_bg"],bd=0); inner.pack(fill="x",padx=1,pady=1)
        self._e=tk.Entry(inner,font=("Segoe UI",10),bg=UI["input_bg"],fg=UI["input_hint"],
                         insertbackground=UI["input_focus"],relief="flat",bd=6)
        self._e.pack(fill="x"); self._e.insert(0,hint)
        self._e.bind("<FocusIn>",self._in); self._e.bind("<FocusOut>",self._out)
    def _in(self,e):
        self._wrap.config(bg=UI["input_focus"])
        if self._e.get()==self.hint: self._e.delete(0,"end"); self._e.config(fg=UI["input_text"])
    def _out(self,e):
        self._wrap.config(bg=UI["input_border"])
        if not self._e.get(): self._e.insert(0,self.hint); self._e.config(fg=UI["input_hint"])
    def get(self):
        v=self._e.get().strip(); return "" if v==self.hint else v


class SpinCard(tk.Frame):
    def __init__(self,parent,label,var,lo=0,hi=10):
        super().__init__(parent,bg=UI["card_bg"],highlightthickness=1,
                         highlightbackground=UI["card_border"],padx=10,pady=6)
        tk.Label(self,text=label,font=("Segoe UI",8),fg=UI["text_muted"],
                 bg=UI["card_bg"],anchor="w").pack(fill="x")
        tk.Spinbox(self,from_=lo,to=hi,textvariable=var,width=4,
                   font=("Segoe UI",12,"bold"),bg=UI["input_bg"],fg=UI["text_dark"],
                   buttonbackground=UI["card_border"],relief="flat",bd=3,
                   insertbackground=UI["blue"]).pack(anchor="w",pady=(3,0))


def PBtn(p,text,cmd,bg=None,fg="white",px=20,py=9):
    return tk.Button(p,text=text,font=("Segoe UI",10,"bold"),
                     bg=bg or UI["btn_gold"],fg=fg,
                     activebackground=UI["gold_light"],activeforeground=UI["text_dark"],
                     relief="flat",bd=0,padx=px,pady=py,cursor="hand2",command=cmd)

def SBtn(p,text,cmd):
    return tk.Button(p,text=text,font=("Segoe UI",9),bg=UI["btn_sec"],fg=UI["btn_sec_fg"],
                     activebackground=UI["card_border"],relief="flat",bd=0,
                     padx=16,pady=9,cursor="hand2",command=cmd)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dream Home Architect")
        self.configure(bg=UI["page_bg"])
        self.geometry("1360x820"); self.minsize(1100,700); self.resizable(True,True)
        self.profile=UserProfile(); self.spec=HouseSpec()
        self.plans:List[FloorPlan]=[]; self.chosen:Optional[int]=None
        self.R=Renderer(); self._build_shell(); self._step1()

    def _build_shell(self):
        hdr=tk.Frame(self,bg=UI["header_bg"]); hdr.pack(fill="x",side="top")
        row=tk.Frame(hdr,bg=UI["header_bg"]); row.pack(fill="x",padx=20,pady=10)
        tk.Frame(row,bg=UI["gold"],width=4).pack(side="left",fill="y",padx=(0,12))
        tk.Label(row,text="🏠",font=("Segoe UI Emoji",18),bg=UI["header_bg"],fg=UI["gold"]).pack(side="left",padx=(0,8))
        tk.Label(row,text="DREAM HOME ARCHITECT",font=("Segoe UI",16,"bold"),
                 bg=UI["header_bg"],fg=UI["gold"]).pack(side="left")
        tk.Label(row,text="  |  AI-Powered Floor Plan Studio",font=("Segoe UI",10),
                 bg=UI["header_bg"],fg="#8899BB").pack(side="left")
        self.stepbar=StepBar(self); self.stepbar.pack(fill="x",side="top")
        self._body=tk.Frame(self,bg=UI["page_bg"]); self._body.pack(fill="both",expand=True,side="top")

    def _clear(self):
        for w in self._body.winfo_children(): w.destroy()

    def _step1(self):
        self.stepbar.set_step(0); self._clear()
        outer=tk.Frame(self._body,bg=UI["page_bg"]); outer.pack(fill="both",expand=True)
        side=tk.Frame(outer,bg=UI["sidebar_bg"],width=340)
        side.pack(side="left",fill="y"); side.pack_propagate(False); self._deco(side)
        form_outer=tk.Frame(outer,bg=UI["form_bg"]); form_outer.pack(side="left",fill="both",expand=True)
        form=tk.Frame(form_outer,bg=UI["form_bg"])
        form.place(relx=0.5,rely=0.5,anchor="center")
        tk.Label(form,text="Welcome",font=("Segoe UI",26,"bold"),fg=UI["text_dark"],bg=UI["form_bg"]).pack(anchor="w")
        tk.Label(form,text="Tell us about yourself to begin.",font=("Segoe UI",10),
                 fg=UI["text_muted"],bg=UI["form_bg"]).pack(anchor="w",pady=(3,16))
        self._f_name   =Field(form,"FULL NAME","e.g. Ahmed Raza")
        self._f_age    =Field(form,"AGE","e.g. 35")
        self._f_address=Field(form,"ADDRESS","e.g. Model Town, Lahore")
        self._f_phone  =Field(form,"PHONE","e.g. 0300-1234567 (optional)")
        tk.Frame(form,bg=UI["card_border"],height=1).pack(fill="x",pady=14)
        self._err1=tk.Label(form,text="",font=("Segoe UI",9),fg=UI["error"],bg=UI["form_bg"])
        self._err1.pack(anchor="w",pady=(0,8))
        PBtn(form,"Next  →  House Details",self._val1).pack(anchor="w")

    def _deco(self,frame):
        c=tk.Canvas(frame,bg=UI["sidebar_bg"],highlightthickness=0); c.pack(fill="both",expand=True)
        def draw(ev=None):
            c.delete("all"); w=c.winfo_width() or 340; h=c.winfo_height() or 800
            for x in range(0,w,28):
                for y in range(0,h,28): c.create_oval(x-1,y-1,x+1,y+1,fill="#2A3D5A",outline="")
            cx,cy=w//2,h//2; s=min(w,h)*.26
            for x0,y0,x1,y1 in [(-s*1.1,-s*0.9,-s*.05,-s*.05),(s*.05,-s*.9,s*1.1,-s*.05),
                                   (-s*1.1,s*.05,-s*.05,s*.9),(s*.05,s*.05,s*1.1,s*.9)]:
                c.create_rectangle(cx+x0+3,cy+y0+3,cx+x1+3,cy+y1+3,fill="#0E1825",outline="")
                c.create_rectangle(cx+x0,cy+y0,cx+x1,cy+y1,fill="#1E3050",outline=UI["gold"],width=2)
            c.create_line(cx-s*.05,cy-s*.95,cx-s*.05,cy+s*.95,fill=UI["gold"],width=2)
            c.create_line(cx-s*1.15,cy-s*.05,cx+s*1.15,cy-s*.05,fill=UI["gold"],width=2)
            for r in [s*.9,s*1.35,s*1.78]: c.create_oval(cx-r,cy-r,cx+r,cy+r,outline=UI["gold"],width=1)
            c.create_text(cx,cy+s*1.35,text="YOUR DREAM HOME",font=("Segoe UI",11,"bold"),fill=UI["gold"])
            c.create_text(cx,cy+s*1.54,text="AWAITS YOU",font=("Segoe UI",9),fill=UI["text_muted"])
            c.create_text(cx,h-30,text="Step 1 of 4  —  Client Profile",font=("Segoe UI",8),fill=UI["text_muted"])
        c.bind("<Configure>",draw); c.after(60,draw)

    def _val1(self):
        n=self._f_name.get(); a=self._f_age.get()
        addr=self._f_address.get(); ph=self._f_phone.get()
        if not n: self._err1.config(text="⚠  Please enter your full name."); return
        if not a or not a.isdigit() or not(1<=int(a)<=120):
            self._err1.config(text="⚠  Please enter a valid age."); return
        if not addr: self._err1.config(text="⚠  Please enter your address."); return
        self.profile=UserProfile(name=n,age=a,address=addr,phone=ph); self._step2()

    def _step2(self):
        self.stepbar.set_step(1); self._clear()
        outer=tk.Frame(self._body,bg=UI["page_bg"]); outer.pack(fill="both",expand=True)
        form_outer=tk.Frame(outer,bg=UI["form_bg"]); form_outer.pack(side="left",fill="both",expand=True)
        form=tk.Frame(form_outer,bg=UI["form_bg"])
        form.place(relx=0.5,rely=0.5,anchor="center",relwidth=0.9)

        title_row=tk.Frame(form,bg=UI["form_bg"]); title_row.pack(fill="x",pady=(0,12))
        tk.Label(title_row,text="House Details",font=("Segoe UI",22,"bold"),
                 fg=UI["text_dark"],bg=UI["form_bg"]).pack(side="left")
        tk.Label(title_row,text=f"  |  Client: {self.profile.name}",font=("Segoe UI",10),
                 fg=UI["text_muted"],bg=UI["form_bg"]).pack(side="left",pady=8)

        dim_hdr=tk.Frame(form,bg=UI["form_bg"]); dim_hdr.pack(fill="x")
        tk.Label(dim_hdr,text="◈  Dimensions",font=("Segoe UI",10,"bold"),
                 fg=UI["teal"],bg=UI["form_bg"]).pack(side="left")
        tk.Frame(dim_hdr,bg=UI["card_border"],height=1).pack(side="left",fill="x",expand=True,padx=(8,0),pady=5)

        dim_row=tk.Frame(form,bg=UI["form_bg"]); dim_row.pack(fill="x",pady=6)
        self.v_w=tk.IntVar(value=40); self.v_h=tk.IntVar(value=40)
        SpinCard(dim_row,"Width (ft)",self.v_w,20,200).pack(side="left",padx=(0,8))
        tk.Label(dim_row,text="×",font=("Segoe UI",14,"bold"),fg=UI["text_muted"],bg=UI["form_bg"]).pack(side="left",padx=4)
        SpinCard(dim_row,"Depth (ft)",self.v_h,20,200).pack(side="left")
        self._albl=tk.Label(dim_row,text="",font=("Segoe UI",9),fg=UI["teal"],bg=UI["form_bg"])
        self._albl.pack(side="left",padx=16)
        self.v_w.trace_add("write",self._upd); self.v_h.trace_add("write",self._upd); self._upd()

        rm_hdr=tk.Frame(form,bg=UI["form_bg"]); rm_hdr.pack(fill="x",pady=(10,4))
        tk.Label(rm_hdr,text="◈  Rooms Required",font=("Segoe UI",10,"bold"),
                 fg=UI["teal"],bg=UI["form_bg"]).pack(side="left")
        tk.Frame(rm_hdr,bg=UI["card_border"],height=1).pack(side="left",fill="x",expand=True,padx=(8,0),pady=5)

        self.v_bed=tk.IntVar(value=2); self.v_master=tk.IntVar(value=1)
        self.v_bath=tk.IntVar(value=2); self.v_kit=tk.IntVar(value=1)
        self.v_tv=tk.IntVar(value=1);  self.v_dining=tk.IntVar(value=1)
        self.v_study=tk.IntVar(value=0); self.v_store=tk.IntVar(value=0); self.v_garage=tk.IntVar(value=0)

        grid=tk.Frame(form,bg=UI["form_bg"]); grid.pack(fill="x",pady=4)
        defs=[("Bedrooms",self.v_bed,0,6),("Master Bedroom",self.v_master,0,1),
              ("Bathrooms",self.v_bath,0,4),("Kitchens",self.v_kit,0,2),
              ("TV Lounges",self.v_tv,0,3),("Dining Rooms",self.v_dining,0,2),
              ("Study Rooms",self.v_study,0,2),("Store Rooms",self.v_store,0,2),("Garage",self.v_garage,0,1)]
        for i,(lbl,var,lo,hi) in enumerate(defs):
            r,col=divmod(i,3)
            SpinCard(grid,lbl,var,lo,hi).grid(row=r,column=col,padx=4,pady=4,sticky="ew")
            grid.columnconfigure(col,weight=1)

        tk.Frame(form,bg=UI["card_border"],height=1).pack(fill="x",pady=12)
        self._err2=tk.Label(form,text="",font=("Segoe UI",9),fg=UI["error"],bg=UI["form_bg"])
        self._err2.pack(anchor="w",pady=(0,6))
        btn_r=tk.Frame(form,bg=UI["form_bg"]); btn_r.pack(anchor="w")
        SBtn(btn_r,"←  Back",self._step1).pack(side="left",padx=(0,8))
        PBtn(btn_r,"⚡  Generate Floor Plans",self._gen,bg=UI["btn_teal"]).pack(side="left")

    def _upd(self,*_):
        try:
            w,h=self.v_w.get(),self.v_h.get()
            self._albl.config(text=f"  =  {w*h} sq ft  ({w*h*.0929:.0f} m²)")
        except: pass

    def _gen(self):
        try: w,h=self.v_w.get(),self.v_h.get()
        except: self._err2.config(text="⚠  Enter valid dimensions."); return
        if w<20 or h<20: self._err2.config(text="⚠  Minimum 20×20 ft."); return
        self.spec=HouseSpec(width=w,depth=h,
            n_bed=self.v_bed.get(),n_master=self.v_master.get(),
            n_bath=self.v_bath.get(),n_kit=self.v_kit.get(),
            n_tv=self.v_tv.get(),n_dining=self.v_dining.get(),
            n_study=self.v_study.get(),n_store=self.v_store.get(),
            n_garage=self.v_garage.get())
        self.plans=make_plans(self.spec); self._step3()

    def _step3(self):
        self.stepbar.set_step(2); self._clear(); self.chosen=None
        outer=tk.Frame(self._body,bg=UI["page_bg"]); outer.pack(fill="both",expand=True)
        top=tk.Frame(outer,bg=UI["white"],highlightthickness=1,highlightbackground=UI["card_border"])
        top.pack(fill="x",padx=10,pady=(8,0))
        ti=tk.Frame(top,bg=UI["white"]); ti.pack(fill="x",padx=16,pady=8)
        tk.Label(ti,text="Select Your Preferred Floor Plan",font=("Segoe UI",14,"bold"),
                 fg=UI["text_dark"],bg=UI["white"]).pack(side="left")
        tk.Label(ti,text=f"  {self.profile.name}    {self.spec.width}×{self.spec.depth} ft    {int(self.spec.width*self.spec.depth)} sq ft",
                 font=("Segoe UI",9),fg=UI["text_muted"],bg=UI["white"]).pack(side="right")

        row=tk.Frame(outer,bg=UI["page_bg"]); row.pack(fill="both",expand=True,padx=10,pady=8)
        self._pf=[]; self._pcv=[]; self._pbt=[]
        COLORS=[UI["gold"],UI["teal"],UI["blue"]]

        for i,plan in enumerate(self.plans):
            frm=tk.Frame(row,bg=UI["white"],highlightthickness=2,highlightbackground=UI["card_border"])
            frm.pack(side="left",fill="both",expand=True,padx=5); self._pf.append(frm)
            ph=tk.Frame(frm,bg=COLORS[i],pady=8); ph.pack(fill="x")
            tk.Label(ph,text=plan.name,font=("Segoe UI",12,"bold"),bg=COLORS[i],fg="white").pack()
            tk.Label(ph,text=plan.tag,font=("Segoe UI",8),bg=COLORS[i],fg="white").pack(pady=(1,0))
            cv=tk.Canvas(frm,bg=UI["fp_paper"],highlightthickness=0)
            cv.pack(fill="both",expand=True,padx=4,pady=4); self._pcv.append(cv)
            btn=tk.Button(frm,text=f"Select  {plan.name}",font=("Segoe UI",10,"bold"),
                          bg=UI["btn_sec"],fg=UI["btn_sec_fg"],
                          activebackground=COLORS[i],activeforeground="white",
                          relief="flat",bd=0,pady=9,cursor="hand2",
                          command=lambda idx=i:self._sel(idx))
            btn.pack(fill="x",padx=4,pady=(0,4)); self._pbt.append(btn)

        bot=tk.Frame(outer,bg=UI["white"],highlightthickness=1,highlightbackground=UI["card_border"])
        bot.pack(fill="x",padx=10,pady=(0,8))
        bi=tk.Frame(bot,bg=UI["white"]); bi.pack(fill="x",padx=14,pady=8)
        SBtn(bi,"←  Back",self._step2).pack(side="left")
        self._sel_lbl=tk.Label(bi,text="Click a plan to select it",font=("Segoe UI",9),
                               fg=UI["text_muted"],bg=UI["white"])
        self._sel_lbl.pack(side="left",padx=14)
        self._nxt=tk.Button(bi,text="View Summary  →",font=("Segoe UI",10,"bold"),
                            bg=UI["card_border"],fg=UI["text_muted"],
                            relief="flat",bd=0,padx=22,pady=9,
                            cursor="hand2",state="disabled",command=self._step4)
        self._nxt.pack(side="right")

        def draw_all():
            for i,plan in enumerate(self.plans):
                self.R.draw(self._pcv[i],plan,self.spec.width,self.spec.depth,pad=40)
        outer.after(120,draw_all)
        outer.bind("<Configure>",lambda e:outer.after(80,draw_all))

    def _sel(self,idx):
        self.chosen=idx
        COLORS=[UI["gold"],UI["teal"],UI["blue"]]; names=["A","B","C"]
        for i,(frm,btn) in enumerate(zip(self._pf,self._pbt)):
            if i==idx:
                frm.config(highlightbackground=COLORS[i],highlightthickness=3)
                btn.config(bg=COLORS[i],fg="white",text=f"✔  Plan {names[i]} Selected")
                self.R.draw(self._pcv[i],self.plans[i],self.spec.width,self.spec.depth,pad=40,selected=True)
            else:
                frm.config(highlightbackground=UI["card_border"],highlightthickness=2)
                btn.config(bg=UI["btn_sec"],fg=UI["btn_sec_fg"],text=f"Select  Plan {names[i]}")
                self.R.draw(self._pcv[i],self.plans[i],self.spec.width,self.spec.depth,pad=40)
        self._sel_lbl.config(text=f"✔  Plan {names[idx]} selected  —  {self.plans[idx].tag}",fg=COLORS[idx])
        self._nxt.config(state="normal",bg=COLORS[idx],fg="white")

    def _step4(self):
        if self.chosen is None: return
        self.stepbar.set_step(3); self._clear()
        plan=self.plans[self.chosen]; w,h=self.spec.width,self.spec.depth
        COLORS=[UI["gold"],UI["teal"],UI["blue"]]; acc=COLORS[self.chosen]
        outer=tk.Frame(self._body,bg=UI["page_bg"]); outer.pack(fill="both",expand=True)

        top=tk.Frame(outer,bg=UI["white"],highlightthickness=1,highlightbackground=UI["card_border"])
        top.pack(fill="x",padx=10,pady=(8,0))
        ti=tk.Frame(top,bg=UI["white"]); ti.pack(fill="x",padx=16,pady=10)
        tk.Label(ti,text="✔  Your Selected Floor Plan",font=("Segoe UI",14,"bold"),
                 fg=UI["text_dark"],bg=UI["white"]).pack(side="left")
        tk.Label(ti,text=f"{plan.name}  —  {plan.tag}",font=("Segoe UI",10),fg=acc,bg=UI["white"]).pack(side="right")

        body=tk.Frame(outer,bg=UI["page_bg"]); body.pack(fill="both",expand=True,padx=10,pady=8)
        left=tk.Frame(body,bg=UI["white"],highlightthickness=2,highlightbackground=acc)
        left.pack(side="left",fill="both",expand=True,padx=(0,6))
        tk.Frame(left,bg=acc,height=6).pack(fill="x")
        self._sum_cv=tk.Canvas(left,bg=UI["fp_paper"],highlightthickness=0)
        self._sum_cv.pack(fill="both",expand=True,padx=6,pady=6)

        right=tk.Frame(body,bg=UI["page_bg"],width=340)
        right.pack(side="left",fill="y",padx=(6,0)); right.pack_propagate(False)

        def info_card(parent,title,acc_color,rows):
            card=tk.Frame(parent,bg=UI["white"],highlightthickness=1,
                          highlightbackground=UI["card_border"],pady=10,padx=0)
            card.pack(fill="x",pady=(0,8))
            tk.Frame(card,bg=acc_color,width=4).pack(side="left",fill="y")
            cont=tk.Frame(card,bg=UI["white"],padx=10); cont.pack(side="left",fill="both",expand=True)
            tk.Label(cont,text=title,font=("Segoe UI",10,"bold"),fg=UI["text_dark"],bg=UI["white"]).pack(anchor="w")
            tk.Frame(cont,bg=UI["card_border"],height=1).pack(fill="x",pady=(4,6))
            for lbl,val in rows:
                r=tk.Frame(cont,bg=UI["white"]); r.pack(fill="x",pady=2)
                tk.Label(r,text=lbl+":",font=("Segoe UI",8,"bold"),fg=UI["text_muted"],
                         bg=UI["white"],width=12,anchor="w").pack(side="left")
                tk.Label(r,text=val,font=("Segoe UI",9),fg=UI["text_body"],
                         bg=UI["white"],anchor="w",wraplength=200,justify="left").pack(side="left",padx=4)

        info_card(right,"👤  Client Profile",acc,[
            ("Name",self.profile.name),("Age",self.profile.age+" years"),
            ("Address",self.profile.address),("Phone",self.profile.phone or "—")])
        info_card(right,"🏠  House Specifications",UI["blue"],[
            ("Dimensions",f"{w}' × {h}'"),
            ("Area",f"{int(w*h)} sq ft  /  {w*h*.0929:.0f} m²"),
            ("Bedrooms",str(self.spec.n_bed+self.spec.n_master)),
            ("Bathrooms",str(self.spec.n_bath)),("Kitchens",str(self.spec.n_kit)),
            ("TV Lounges",str(self.spec.n_tv)),("Total Rooms",str(len(plan.cells)))])

        badge=tk.Frame(right,bg=UI["white"],highlightthickness=2,highlightbackground=acc,pady=10,padx=12)
        badge.pack(fill="x",pady=(0,8))
        tk.Label(badge,text="✔  SELECTED",font=("Segoe UI",8,"bold"),fg=acc,bg=UI["white"]).pack(anchor="w")
        tk.Label(badge,text=plan.name,font=("Segoe UI",16,"bold"),fg=UI["text_dark"],bg=UI["white"]).pack(anchor="w")
        tk.Label(badge,text=plan.tag,font=("Segoe UI",9),fg=UI["text_muted"],bg=UI["white"]).pack(anchor="w")
        descs={"classic":"Traditional grid — adapts to your room count.",
               "open":"Open-concept — spacious & modern.",
               "courtyard":"Courtyard-centred — airy & elegant."}
        tk.Label(badge,text=descs.get(plan.style,""),font=("Segoe UI",8,"italic"),
                 fg=UI["text_muted"],bg=UI["white"],wraplength=280,justify="left").pack(anchor="w",pady=(5,0))

        bf=tk.Frame(right,bg=UI["page_bg"]); bf.pack(fill="x",pady=(0,6))
        SBtn(bf,"←  Back to Plans",self._step3).pack(fill="x",pady=(0,5))
        PBtn(bf,"🔁  New Design",self._step1,bg=UI["header_bg"],fg=UI["gold"]).pack(fill="x")

        foot=tk.Frame(outer,bg=UI["header_bg"],pady=6); foot.pack(fill="x",side="bottom")
        tk.Label(foot,text=f"Dream Home Architect   |   Client: {self.profile.name}   |   {plan.name} Selected   |   {w}×{h} ft",
                 font=("Segoe UI",8),bg=UI["header_bg"],fg="#8899BB").pack()

        def ds(): self.R.draw(self._sum_cv,plan,w,h,pad=52,selected=True)
        self._sum_cv.after(120,ds)
        self._sum_cv.bind("<Configure>",lambda e:self._sum_cv.after(60,ds))


if __name__=="__main__":
    app=App()
    app.mainloop()
