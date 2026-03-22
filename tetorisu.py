import pyxel
import random

# 定数の設定
TILE_SIZE = 8
BOARD_WIDTH = 10 
BOARD_HEIGHT = 20

# 1. ブロックの形のデータを定義
SHAPES = {
    'I': ([[0, 1], [1, 1], [2, 1], [3, 1]],12),
    'O': ([[1, 1], [2, 1], [1, 2], [2, 2]],10),
    'S': ([[1, 1], [2, 1], [0, 2], [1, 2]],3),
    'Z': ([[0, 1], [1, 1], [1, 2], [2, 2]],8),
    'J': ([[0, 1], [0, 2], [1, 2], [2, 2]],4),
    'L': ([[2, 1], [0, 2], [1, 2], [2, 2]],9),
    'T': ([[1, 1], [0, 2], [1, 2], [2, 2]],2)
}

class Tetris:
    def __init__(self):
        # ウィンドウ初期化
        pyxel.init(BOARD_WIDTH * TILE_SIZE + 40, BOARD_HEIGHT * TILE_SIZE + 20)
        
        self.reset()

        pyxel.run(self.update, self.draw)
    def reset(self):
        self.board = [[0 for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]
        self.score = 0
        self.is_game_over = False
        self.frame_count = 0 
        self.next_shape_name = random.choice(list(SHAPES.keys()))
        self.spawn_new_piece()

    def spawn_new_piece(self):
        """新しいブロックを画面の一番上に生成する"""
        shape_name = self.next_shape_name
        self.cur_shape,self.cur_color = SHAPES[shape_name]
        self.cur_x = BOARD_WIDTH // 2 - 2
        self.cur_y = 0
        
        self.next_shape_name = random.choice(list(SHAPES.keys()))
        # 出現した瞬間に他のブロックと重なっていたらゲームオーバー（ボードをリセット）
        if not self.is_valid_pos(self.cur_x, self.cur_y):
            self.is_game_over = True

    def is_valid_pos(self, nx, ny):
        """指定した位置(nx, ny)にブロックが置けるかチェックする"""
        for bx, by in self.cur_shape:
            tx, ty = nx + bx, ny + by
            # 画面の端からはみ出していないか
            if tx < 0 or tx >= BOARD_WIDTH or ty >= BOARD_HEIGHT:
                return False
            # すでにブロックが置かれている場所ではないか
            if ty >= 0 and self.board[ty][tx] != 0:
                return False
        return True

    def rotate_shape(self):
        """ブロックを90度回転させる"""
        # (x, y) を (-y, x) に入れ替えることで90度回転を表現
        new_shape = [[-by, bx] for bx, by in self.cur_shape]
        
        old_shape = self.cur_shape
        self.cur_shape = new_shape
        
        # 回転した結果、壁やブロックにぶつかるならキャンセル
        if not self.is_valid_pos(self.cur_x, self.cur_y):
            self.cur_shape = old_shape

    def freeze_and_new_piece(self):
        """ブロックをボードに固定し、次のブロックを出す"""
        for bx, by in self.cur_shape:
            tx, ty = self.cur_x + bx, self.cur_y + by
            if 0 <= ty < BOARD_HEIGHT and 0 <= tx < BOARD_WIDTH:
                # ボードに色番号を記録
                self.board[ty][tx] = self.cur_color
        #ライン消去
        self.check_lines()
        # 次のブロックを出す
        self.spawn_new_piece()
    def check_lines(self):
        new_board = []
        lines_cleared = 0
        
        for row in self.board:
            #0が含まれていない行
            if 0 not in row:
                lines_cleared += 1
            else:
                #揃ってない行だけ残す
                new_board.append(row)
        #消えた分だけ、上の空の行を追加する
        for _ in range(lines_cleared):
            new_board.insert(0,[0 for _ in range(BOARD_WIDTH)])
        #ボードを更新し、スコアを加算（1列10点）
        self.board = new_board
        self.score += lines_cleared*10

    def update(self) :
        self.frame_count += 1
        #ゲームオーバー時はリスタート判定だけ行う
        if self.is_game_over:
            if pyxel.btnp(pyxel.KEY_R):
                self.reset()
            return#これ以降の移動処理などはしない

        # 1. 回転処理 (上キー または スペースキー)
        if pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.KEY_SPACE):
            self.rotate_shape()

        # 2. 左右移動
        if pyxel.btnp(pyxel.KEY_LEFT):
            if self.is_valid_pos(self.cur_x - 1, self.cur_y):
                self.cur_x -= 1
        if pyxel.btnp(pyxel.KEY_RIGHT):
            if self.is_valid_pos(self.cur_x + 1, self.cur_y):
                self.cur_x += 1

        # 3. 落下処理 (30フレームごとに1マス)
        if self.frame_count % 30 == 0:
            if self.is_valid_pos(self.cur_x, self.cur_y + 1):
                self.cur_y += 1
            else:
                self.freeze_and_new_piece()

        # 4. 下キーで手動落下
        if pyxel.btnp(pyxel.KEY_DOWN):
            if self.is_valid_pos(self.cur_x, self.cur_y + 1):
                self.cur_y += 1
            else:
                self.freeze_and_new_piece()

    def draw(self):
        pyxel.cls(0)
        
        # ボード（背景と固定されたブロック）の描画
        for y in range(BOARD_HEIGHT):
            for x in range(BOARD_WIDTH):
                rect_x, rect_y = x * TILE_SIZE + 10, y * TILE_SIZE + 10
                if self.board[y][x] == 0:
                    # 空きマスは青い枠
                    pyxel.rectb(rect_x, rect_y, TILE_SIZE, TILE_SIZE, 1)
                else:
                    # 固定ブロックはボードに保存された色で塗る
                    pyxel.rect(rect_x, rect_y, TILE_SIZE, TILE_SIZE, self.board[y][x])

        # 操作中のブロックを描画
        for bx, by in self.cur_shape:
            draw_x = (self.cur_x + bx) * TILE_SIZE + 10
            draw_y = (self.cur_y + by) * TILE_SIZE + 10
            pyxel.rect(draw_x, draw_y, TILE_SIZE, TILE_SIZE, self.cur_color)
        
        next_x = BOARD_WIDTH * TILE_SIZE + 15
        pyxel.text(next_x,20,"NEXT",7)

        #次のブロックの形を取得して描画
        n_shape,n_color = SHAPES[self.next_shape_name]
        for bx,by in n_shape:
            draw_x = next_x + bx * TILE_SIZE 
            draw_y = 35 + by * TILE_SIZE
            pyxel.rect(draw_x,draw_y,TILE_SIZE,TILE_SIZE,n_color)
        pyxel.text(5,5,f"SCORE:{self.score}",7)

        if self.is_game_over:
            #画面を少し暗くする
            pyxel.rect(10,70,100,30,0)
            pyxel.text(35,80,"GAME OVER",7)
            pyxel.text(25,90,"Press R to Restart",6)
# 実行
Tetris()