def pawn_moves(r, c, piece, board_state, current_card=None):
    moves=[]
    direction=-1 if piece.isupper() else 1
    if (piece.isupper() and r==6) or (piece.islower() and r==1): max_step=2
    else: max_step=1
    if current_card=="Повышенная репутация": max_step+=1
    for step in range(1,max_step+1):
        nr=r+step*direction
        if 0<=nr<8 and board_state[nr][c]==' ':
            moves.append((nr,c))
        else: break
    for dc in [-1,1]:
        nr=r+direction; nc=c+dc
        if 0<=nr<8 and 0<=nc<8:
            target=board_state[nr][nc]
            if target!=' ' and target.isupper()!=piece.isupper(): moves.append((nr,nc))
    return moves

def straight_moves(r,c,piece,board_state):
    moves=[]
    directions=[(0,1),(1,0),(0,-1),(-1,0)]
    for dr,dc in directions:
        for i in range(1,8):
            nr=r+dr*i; nc=c+dc*i
            if 0<=nr<8 and 0<=nc<8:
                target=board_state[nr][nc]
                if target==' ':
                    moves.append((nr,nc))
                else:
                    if target.isupper()!=piece.isupper(): moves.append((nr,nc))
                    break
    return moves

def diagonal_moves(r,c,piece,board_state):
    moves=[]
    directions=[(1,1),(1,-1),(-1,1),(-1,-1)]
    for dr,dc in directions:
        for i in range(1,8):
            nr=r+dr*i; nc=c+dc*i
            if 0<=nr<8 and 0<=nc<8:
                target=board_state[nr][nc]
                if target==' ':
                    moves.append((nr,nc))
                else:
                    if target.isupper()!=piece.isupper(): moves.append((nr,nc))
                    break
    return moves

def knight_moves(r,c,piece,board_state):
    moves=[]
    for dr,dc in [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
        nr=r+dr; nc=c+dc
        if 0<=nr<8 and 0<=nc<8:
            target=board_state[nr][nc]
            if target==' ' or target.isupper()!=piece.isupper(): moves.append((nr,nc))
    return moves

def king_moves(r,c,piece,board_state):
    moves=[]
    for dr in [-1,0,1]:
        for dc in [-1,0,1]:
            if dr==0 and dc==0: continue
            nr=r+dr; nc=c+dc
            if 0<=nr<8 and 0<=nc<8:
                target=board_state[nr][nc]
                if target==' ' or target.isupper()!=piece.isupper(): moves.append((nr,nc))
    return moves

def get_piece_moves(r,c,board_state,ignore_check=False):
    piece=board_state[r][c]
    if piece.lower()=='p': return pawn_moves(r,c,piece,board_state)
    if piece.lower()=='r': return straight_moves(r,c,piece,board_state)
    if piece.lower()=='b': return diagonal_moves(r,c,piece,board_state)
    if piece.lower()=='q': return straight_moves(r,c,piece,board_state)+diagonal_moves(r,c,piece,board_state)
    if piece.lower()=='n': return knight_moves(r,c,piece,board_state)
    if piece.lower()=='k': return king_moves(r,c,piece,board_state)
    return []
