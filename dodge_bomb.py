import os
import sys
import random
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DELTA={
    pg.K_UP:(0,-5),
    pg.K_DOWN:(0,+5),
    pg.K_LEFT:(-5,0),
    pg.K_RIGHT:(+5,0)
    }
def check_bound(rct):
    """
    引数：こうかとんRectかばくだんRect
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """

    yoko,tate=True,True
    if(rct.left<0 or WIDTH<rct.right):# 横方向判定
        yoko=False
    if(rct.top<0 or HEIGHT<rct.bottom):# 縦方向判定
        tate=False
    return (yoko,tate)
def gameover(screen: pg.Surface) -> None:

    """
    ゲームオーバー時に画面をブラックアウトし、
    泣いているこうかとんと「Game Over」の文字列を5秒間表示する
    引数 screen：画面Surface
    """

    black=pg.Surface((WIDTH,HEIGHT))
    pg.draw.rect(black,(0,0,0),pg.Rect(0,0,WIDTH,HEIGHT))
    black.set_alpha(200)

    fonto=pg.font.Font(None,80)
    gmov=fonto.render("Game Over",True,(255,255,255))
    gmov_rct=gmov.get_rect(center=(WIDTH/2,HEIGHT/2))
    black.blit(gmov,gmov_rct)

    kcry1_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    kcry1_rct = kcry1_img.get_rect(center = (WIDTH/2-200, HEIGHT/2))
    black.blit(kcry1_img,kcry1_rct)

    kcry2_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    kcry2_rct = kcry2_img.get_rect(center = (WIDTH/2+200, HEIGHT/2))
    black.blit(kcry2_img,kcry2_rct)
    
    screen.blit(black,[0,0])
    pg.display.update()
    time.sleep(5)

def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    サイズの異なる爆弾Surfaceを要素とするリストと加速度リストを返す
    戻り値：タプル（爆弾Surfaceのリスト, 加速度のリスト）
    """
    bb_imgs=[]
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs,bb_accs
def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")   

    tmr = 0
    
    bb_img_acc=init_bb_imgs()# 爆弾画像リストと加速度リストの取得
    bb_imgs=bb_img_acc[0]
    bb_accs=bb_img_acc[1]

    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    
    bb_img = bb_imgs[min(tmr//500,9)]#pg.Surface((20,20))#空のSurface
    pg.draw.circle(bb_img,(255,0,0),(10,10),10)#半径10の赤い円
    bb_img.set_colorkey((0,0,0))#黒い部分の透過
    bb_rct=bb_img.get_rect()#爆弾rectの取得
    bb_rct.centerx=random.randint(0,WIDTH)#横初期位置
    bb_rct.centery=random.randint(0,HEIGHT)#縦初期位置
       
    vx,vy=5,5#爆弾移動速度
    avx=vx*bb_accs[min(tmr//500,9)]# 加速後の横速度
    avy=vy*bb_accs[min(tmr//500,9)]# 加速後の縦速度
    
    clock = pg.time.Clock()
    
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        if kk_rct.colliderect(bb_rct):
                    gameover(screen)
                    return
        screen.blit(bg_img, [0, 0]) # こうかとんと爆弾の衝突判定

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        """
        if key_lst[pg.K_UP]:
            sum_mv[1] -= 5
        if key_lst[pg.K_DOWN]:
            sum_mv[1] += 5
        if key_lst[pg.K_LEFT]:
            sum_mv[0] -= 5
        if key_lst[pg.K_RIGHT]:
            sum_mv[0] += 5
        """
        for key,mv in DELTA.items():# 押下キーに応じた移動量の合計計算
            if key_lst[key]:
                sum_mv[0]+=mv[0] #横移動量
                sum_mv[1]+=mv[1] #縦移動量

        kk_rct.move_ip(sum_mv)# こうかとんの移動
        judge_k=check_bound(kk_rct)
        if judge_k[0]==False or judge_k[1]==False:# こうかとんの画面外判定
            kk_rct.move_ip(-sum_mv[0],-sum_mv[1])
        bb_img = bb_imgs[min(tmr//500,9)]# 時間に応じた爆弾画像の選択
        bb_rct.move_ip(avx,avy)# 爆弾の移動
        check_bound(bb_rct)
        judge_b=check_bound(bb_rct)
        if judge_b[0]==False:# 爆弾の横方向画面外判定
            kk_rct.move_ip(-sum_mv[0],0)
            vx*=-1
        if judge_b[1]==False:# 爆弾の縦方向画面外判定
            kk_rct.move_ip(0,-sum_mv[1])
            vy*=-1

        avx=vx*bb_accs[min(tmr//500,9)]# 時間に応じて横速度の更新
        avy=vy*bb_accs[min(tmr//500,9)]# 時間に応じて縦速度の更新
        bb_rct.width=bb_img.get_rect().width # 爆弾Rectの幅を更新  
        bb_rct.height=bb_img.get_rect().height# 爆弾Rectの高さを更新
        
        screen.blit(kk_img, kk_rct)# こうかとんの描画
        screen.blit(bb_img, bb_rct)# 爆弾の描画
        pg.display.update()
        tmr += 1
        clock.tick(50)

if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
