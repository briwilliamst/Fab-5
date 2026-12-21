import time
import math
import random
import sys
import tkinter as tk
import tkinter.font as tkfont
import tkinter.simpledialog as simpledialog


def pause(seconds):
    """Replacement for time.sleep(): waits without freezing the window."""
    end = time.time() + seconds
    while True:
        remaining = end - time.time()
        if remaining <= 0:
            break
        Canvas.refresh_active()
        time.sleep(min(0.002, max(remaining, 0)))


class Canvas:
    """Small version of the Code in Place Canvas built on tkinter."""

    _active = None

    @classmethod
    def refresh_active(cls):
        if cls._active is not None:
            cls._active._refresh(full=True)

    def __init__(self, width=800, height=600):
        self.width = width
        self.height = height
        self.root = tk.Tk()
        self.root.title("FAB 5")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.canvas = tk.Canvas(self.root, width=width, height=height,
                                bg="white", highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_click)
        self._clicks = []
        self._closed = False
        self._fonts = {}
        Canvas._active = self
        self._refresh(full=True)

    # ---------- internal helpers ----------
    def _on_close(self):
        self._closed = True
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def _on_click(self, event):
        self._clicks.append((event.x, event.y))

    def _refresh(self, full=False):
        if self._closed:
            sys.exit(0)
        try:
            if full:
                self.root.update()
            else:
                self.root.update_idletasks()
        except tk.TclError:
            self._closed = True
            sys.exit(0)

    @staticmethod
    def _color(c, default=""):
        return default if c is None else c

    # ---------- drawing ----------
    def create_rectangle(self, x1, y1, x2, y2, color="black", outline=None):
        obj = self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=self._color(color), outline=self._color(outline), width=1)
        self._refresh()
        return obj

    def create_oval(self, x1, y1, x2, y2, color="black", outline=None):
        obj = self.canvas.create_oval(
            x1, y1, x2, y2,
            fill=self._color(color), outline=self._color(outline), width=1)
        self._refresh()
        return obj

    def create_text(self, x, y, text="", font="Arial", font_size=12,
                    color="black", anchor="nw"):
        anchors = {"center": "center", "c": "center", "centre": "center"}
        anchor = anchors.get(str(anchor).lower(), str(anchor).lower())
        key = (font, int(font_size))
        if key not in self._fonts:
            # negative size = pixels (same as in Code in Place)
            self._fonts[key] = tkfont.Font(family=font, size=-int(font_size))
        obj = self.canvas.create_text(
            x, y, text=str(text), font=self._fonts[key],
            fill=color, anchor=anchor)
        self._refresh()
        return obj

    def clear(self):
        self.canvas.delete("all")
        self._refresh()

    # ---------- movement / position ----------
    def move(self, obj, dx, dy):
        self.canvas.move(obj, dx, dy)
        self._refresh()

    def moveto(self, obj, x, y):
        left, top = self.get_left_x(obj), self.get_top_y(obj)
        self.canvas.move(obj, x - left, y - top)
        self._refresh()

    def get_left_x(self, obj):
        return self.canvas.coords(obj)[0]

    def get_top_y(self, obj):
        return self.canvas.coords(obj)[1]

    # ---------- mouse ----------
    def get_new_mouse_clicks(self):
        """Return the list of new clicks [(x, y), ...] and clear it."""
        self._refresh(full=True)
        if not self._clicks:
            time.sleep(0.005)   # avoid using 100% CPU in the waiting loops
            return []
        clicks, self._clicks = self._clicks, []
        return clicks

    # ---------- dialog windows (replace input() in the terminal) ----------
    def ask_text(self, prompt, title="FAB 5"):
        """Ask for a text. Closing or cancelling the dialog ends the program."""
        self._refresh(full=True)
        answer = simpledialog.askstring(title, prompt, parent=self.root)
        if answer is None:
            self._on_close()
            sys.exit(0)
        return answer.strip()

    def ask_choice(self, prompt, options, title="FAB 5"):
        """Show a dialog with one button per option and return the chosen index.
        Closing the dialog ends the program."""
        self._refresh(full=True)
        result = {"index": None}
        win = tk.Toplevel(self.root)
        win.title(title)
        win.transient(self.root)
        win.resizable(False, False)

        tk.Label(win, text=prompt, font=("Arial", 13), padx=24, pady=16).pack()
        buttons = tk.Frame(win, padx=16, pady=14)
        buttons.pack()

        def choose(i):
            result["index"] = i
            win.destroy()

        for i, option in enumerate(options):
            tk.Button(buttons, text=option, font=("Arial", 12), width=14,
                      command=lambda i=i: choose(i)).pack(side="left", padx=6)

        # center the dialog over the game window
        win.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - win.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - win.winfo_height()) // 2
        win.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        win.grab_set()
        win.focus_set()
        self.root.wait_window(win)

        if result["index"] is None:
            self._on_close()
            sys.exit(0)
        return result["index"]


# =============================================================================
#  FROM HERE ON: THE GAME (original logic)
# =============================================================================
    
CANVAS_WIDTH = 1200
CANVAS_HEIGHT = 700

DELAY=0.005

"board parameters"
box_width = 50
box_height = 70
margin_of_board = 50       #side margin      
full_rows_of_board = 3
y_board = 280              #"y" coordinate of the top of the board

"boxes that have portals"
portal1_box1 = 17          
portal1_box2 = 35
portal2_box1 = 31
portal2_box2 = 46
portal_random = 33

"dices parameters"
size_dice = 110              
x_dice = 90                 
y_dice = 50

size_little_dices = 30
distance_between_little_dices = 10
y_little_dices = 200
x_little_dices = 50

"score parameters (to show progression of players)"
x_score = 950
y_score = 70
length_score = 200
width_score = 25
separation_between_players = 50
separation_name_score = 10

"screen parameters (to show messages)"
x_screen = 300
y_screen = 50
length_screen = 500
width_screen = 100
color_screen = 'lightblue'
color_text = 'black'

"buttons parameters"
x_button_roll = 320
y_button_roll = 170
length_button_roll = 200
width_button_roll = 70
color_button_roll = 'yellow'
color_text_button_roll = 'black'

x_button_end = 580
y_button_end = y_button_roll
length_button_end = length_button_roll
width_button_end = width_button_roll
color_button_end = 'yellow'
color_text_button_end = 'black'

all_colors = ['red','blue','green','purple']  #color availables for the pieces
size_piece = 0.2*box_width

points_for_fab_five  = 25      #extra points for fab five


def main():
    canvas = Canvas(CANVAS_WIDTH, CANVAS_HEIGHT)    
    intro(canvas)  #show logo

    ON = True   #always True, unless the user doesn't want to play again
    while ON:
        
        mode,n,players_names = instructions(canvas)   #show instructions and ask for user's input

        game = True     #True during the game. If user wants to change mode or players, it's False.
        while game == True:

            "DRAWINGS AND CREATE OBJECTS"
            canvas.create_rectangle(0,0,CANVAS_WIDTH,CANVAS_HEIGHT,"black")  #black background

            boxes_coordinates=[]      #list with the coordinates (tuple) of every box            
            draw_board(canvas,boxes_coordinates,y_board,box_width,box_height,margin_of_board,full_rows_of_board) 
            N = len(boxes_coordinates)                           #number of boxes
            draw_end_text(canvas,boxes_coordinates,N)             #...in last box

            portals=[]                                            #list with the number of boxes of every pair of portals (tuple)
            draw_portals(canvas,boxes_coordinates,portals,(portal1_box1,portal1_box2),box_width,('skyblue','yellow'))
            draw_portals(canvas,boxes_coordinates,portals,(portal2_box1,portal2_box2),box_width,('limegreen','yellow'))
            draw_random_portal(canvas,boxes_coordinates,portal_random,box_width,('orange','yellow'))

            message=("")                                        #message to show in the screen 
            draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text)

            draw_button_roll(canvas,x_button_roll,y_button_roll,length_button_roll,width_button_roll,color_button_roll,color_text_button_roll)
            draw_button_end(canvas,x_button_end,y_button_end,length_button_end,width_button_end,color_button_end,color_text_button_end)

            draw_dice(canvas,x_dice,y_dice,size_dice,5)

            little_dices_coordinates=[]   #list with the coordinates (tuple) of little dices
            for i in range(5):   
                little_dices_coordinates.append((x_little_dices+i*(size_little_dices+distance_between_little_dices),y_little_dices))

            if mode==2:
                random.shuffle(players_names)                     #if multiplayer randomizes the order in which the player play
            
            players=dict(zip(players_names,all_colors))       #create a dictionary with the players and its color                                      
            colors=list(players.values())                     #list with the colors of the players. Same order than list 'players_names'        
            pieces=draw_pieces(canvas,players,colors,boxes_coordinates,size_piece)  #list with the draws of the pieces of the players
            player_in_boxes=create_player_in_boxes(n,N)        #list with the number of players in each box
            winner = ['None']                                  #variable with the name of the winner (not winner yet)
            scores=[0]*n                                        #list with the score of each player                               
            draw_score(canvas,players,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score)


            "SINGLE PLAYER GAME (VS PC)"
            if mode == 1:
                t=0         
                while winner==['None']:
                    if t%2 == 0:           #player's turn
                        player_turn(0,players,players_names,canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text,x_button_roll,y_button_roll,length_button_roll,width_button_roll,x_button_end,y_button_end,length_button_end,width_button_end,x_dice,y_dice,size_dice,size_piece,boxes_coordinates,player_in_boxes,portals,pieces,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score,little_dices_coordinates,size_little_dices,x_little_dices,y_little_dices,distance_between_little_dices,winner,points_for_fab_five,portal_random,colors)
                    else:                   #pc's turn
                        pc_turn(1,players,players_names,canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text,x_dice,y_dice,size_dice,size_piece,boxes_coordinates,player_in_boxes,portals,pieces,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score,little_dices_coordinates,size_little_dices,x_little_dices,y_little_dices,distance_between_little_dices,winner,points_for_fab_five,portal_random,colors)
                    t+=1

                "show message of winner and ask for a new match" 
                if t%2 == 0:                      
                    player_winner_msg = 1    #consider there is a t+=1 after the turn
                else:
                    player_winner_msg = 0
                game,ON=end_game(player_winner_msg,canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text,players_names,game,ON,x_button_roll,y_button_roll,length_button_roll,x_button_end,length_button_end,width_button_roll,color_button_roll,y_button_end,width_button_end,color_button_end)


                "MULTIPLAYER GAME"
            if mode == 2:
                t=0                        #which player has its turn
                while winner==['None']:
                    player_turn(t,players,players_names,canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text,x_button_roll,y_button_roll,length_button_roll,width_button_roll,x_button_end,y_button_end,length_button_end,width_button_end,x_dice,y_dice,size_dice,size_piece,boxes_coordinates,player_in_boxes,portals,pieces,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score,little_dices_coordinates,size_little_dices,x_little_dices,y_little_dices,distance_between_little_dices,winner,points_for_fab_five,portal_random,colors)
                    if t==n-1:              #change turn 
                        t=0
                    else:
                        t+=1

                "show message of winner and ask for a new match"
                if t==0:
                    player_winner_msg = n-1
                else:
                    player_winner_msg = t-1
                game,ON=end_game(player_winner_msg,canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text,players_names,game,ON,x_button_roll,y_button_roll,length_button_roll,x_button_end,length_button_end,width_button_roll,color_button_roll,y_button_end,width_button_end,color_button_end)
    
    goodbye_msg(canvas)     #if user doesn't want to play again


def draw_board(canvas,coordinates,y1,box_width,box_height,margin_of_board,full_rows_of_board):
    "draw the board and create a list of tuples with the coordinates of each box (inside the function draw_box)"
    x1=margin_of_board
    boxes_per_row=(CANVAS_WIDTH-2*margin_of_board)//box_width
    
    for i in range(boxes_per_row):                                #first row (fence-post problem)
        draw_box(canvas,coordinates,x1+i*box_width,y1,box_width,box_height)
            
    if full_rows_of_board>1:
        for i in range(1,full_rows_of_board):

            if i%2!=0:                                            #odd rows (and single box before)
                draw_box(canvas,coordinates,x1+(boxes_per_row-1)*box_width,y1+(2*i-1)*box_height,box_width,box_height)
                for j in range(boxes_per_row,0,-1):
                    draw_box(canvas,coordinates,x1+(j-1)*box_width,y1+2*i*box_height,box_width,box_height)

            else:                                                 #even rows (and single box before)
                draw_box(canvas,coordinates,x1,y1+(2*i-1)*box_height,box_width,box_height)  
                for j in range(boxes_per_row):
                    draw_box(canvas,coordinates,x1+j*box_width,y1+2*i*box_height,box_width,box_height)


def draw_end_text(canvas,coordinates,N): 
    "write word 'end' in the last box"
    canvas.create_text(coordinates[N-1][0],coordinates[N-1][1],text='END',color='white',font_size=20, font='Verdana',anchor='center')  #end text


def draw_box(canvas,coordinates,x1,y1,box_width,box_height):
    "draw a single box and store the coordinates of its center in list 'coordinates'"
    canvas.create_rectangle(x1,y1,x1+box_width,y1+box_height,"black","blue")
    coordinates.append((x1+box_width/2,y1+box_height/2))


def draw_portals(canvas,coordinates,portals,boxes,box_width,colors):
    "draw pair of portals and add their position (n° of box) to list 'portals' "
    portals.append((boxes[0],boxes[1]))   #add portal to list "portals"
    
    radius=[0.4*box_width,0.3*box_width,0.2*box_width,0.1*box_width] 

    for i in range(2):                  #draw portals (2 with 4 circles each)
        for j in range(4):
            if j%2==0:
                canvas.create_oval(coordinates[boxes[i]][0]-radius[j],coordinates[boxes[i]][1]-radius[j],coordinates[boxes[i]][0]+radius[j],coordinates[boxes[i]][1]+radius[j],colors[0])
            else:
                canvas.create_oval(coordinates[boxes[i]][0]-radius[j],coordinates[boxes[i]][1]-radius[j],coordinates[boxes[i]][0]+radius[j],coordinates[boxes[i]][1]+radius[j],colors[1])


def draw_random_portal(canvas,coordinates,portal_random,box_width,colors):
    "draw the random portal"
    radius=[0.4*box_width,0.3*box_width,0.2*box_width,0.1*box_width]
    font_size=40
       
    for j in range(4):
        if j%2==0:
            canvas.create_oval(coordinates[portal_random][0]-radius[j],coordinates[portal_random][1]-radius[j],coordinates[portal_random][0]+radius[j],coordinates[portal_random][1]+radius[j],colors[0])
        else:
            canvas.create_oval(coordinates[portal_random][0]-radius[j],coordinates[portal_random][1]-radius[j],coordinates[portal_random][0]+radius[j],coordinates[portal_random][1]+radius[j],colors[1])

    canvas.create_text(coordinates[portal_random][0],coordinates[portal_random][1],text='?',font='Cooper Black',font_size=font_size,color='black',anchor='center')


def draw_dice(canvas,x1,y1,size,number):   
    "draw the big dice that shows the result of the roll"
    "it uses a function that create each circle of the dice"
    canvas.create_rectangle(x1,y1,x1+size,y1+size,"white")

    if number == 1:
        draw_dice_circles(canvas,x1,y1,size,4)
    elif number == 2:
        draw_dice_circles(canvas,x1,y1,size,1)
        draw_dice_circles(canvas,x1,y1,size,7)
    elif number == 3:
        draw_dice_circles(canvas,x1,y1,size,1)
        draw_dice_circles(canvas,x1,y1,size,4)
        draw_dice_circles(canvas,x1,y1,size,7)
    elif number == 4:
        draw_dice_circles(canvas,x1,y1,size,1)
        draw_dice_circles(canvas,x1,y1,size,3)
        draw_dice_circles(canvas,x1,y1,size,5)
        draw_dice_circles(canvas,x1,y1,size,7)
    elif number == 5:
        draw_dice_circles(canvas,x1,y1,size,1)
        draw_dice_circles(canvas,x1,y1,size,3)
        draw_dice_circles(canvas,x1,y1,size,4)
        draw_dice_circles(canvas,x1,y1,size,5)
        draw_dice_circles(canvas,x1,y1,size,7)
    elif number == 6:
        draw_dice_circles(canvas,x1,y1,size,1)
        draw_dice_circles(canvas,x1,y1,size,2)
        draw_dice_circles(canvas,x1,y1,size,3)
        draw_dice_circles(canvas,x1,y1,size,5)
        draw_dice_circles(canvas,x1,y1,size,6)
        draw_dice_circles(canvas,x1,y1,size,7)


def draw_dice_circles(canvas,x1,y1,size,number_of_circle):
    "draw one of the 7 circles that the dice might have"
    "the circles are arranged from left to right, and from top to bottom, to obtein their number"
    circles_radius = size*0.09

    #aux. coordinates of circles
    x1_pos1 = x1 + size*0.23 - circles_radius  
    x2_pos1 = x1 + size*0.23 + circles_radius
    x1_pos2 = x1 + size*0.5 - circles_radius
    x2_pos2 = x1 + size*0.5 + circles_radius
    x1_pos3 = x1 + size*0.77 - circles_radius
    x2_pos3 = x1 + size*0.77 + circles_radius
    y1_pos1 = y1 + size*0.23 - circles_radius  
    y2_pos1 = y1 + size*0.23 + circles_radius
    y1_pos2 = y1 + size*0.5 - circles_radius
    y2_pos2 = y1 + size*0.5 + circles_radius
    y1_pos3 = y1 + size*0.77 - circles_radius
    y2_pos3 = y1 + size*0.77 + circles_radius

    #draw little circles, depending of the number of the dice
    if number_of_circle == 1:
        canvas.create_oval(x1_pos1,y1_pos1,x2_pos1,y2_pos1)
    elif number_of_circle == 2:
        canvas.create_oval(x1_pos2,y1_pos1,x2_pos2,y2_pos1)
    elif number_of_circle == 3:
        canvas.create_oval(x1_pos3,y1_pos1,x2_pos3,y2_pos1)
    elif number_of_circle == 4:
        canvas.create_oval(x1_pos2,y1_pos2,x2_pos2,y2_pos2)
    elif number_of_circle == 5:
        canvas.create_oval(x1_pos1,y1_pos3,x2_pos1,y2_pos3)
    elif number_of_circle == 6:
        canvas.create_oval(x1_pos2,y1_pos3,x2_pos2,y2_pos3)
    elif number_of_circle == 7:
        canvas.create_oval(x1_pos3,y1_pos3,x2_pos3,y2_pos3)


def draw_score(canvas,players,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score):
    "create the score on the top right"
    k=0     #represent each player
    for i,j in players.items():
        canvas.create_text(x_score-separation_name_score,y_score+(k*separation_between_players),i,color='white',font_size=20,anchor='e')   #name
        canvas.create_rectangle(x_score,y_score-0.5*width_score+(k*separation_between_players),x_score+length_score,y_score+0.5*width_score+(k*separation_between_players),"black",j)  #big empty rectangle
        length_rectangle = scores[k] * length_score / (N-1)     
        canvas.create_rectangle(x_score,y_score-0.5*width_score+(k*separation_between_players),x_score+length_rectangle,y_score+0.5*width_score+(k*separation_between_players),j) #colored rectangle that represents the score
        k=k+1  


def draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text):
    #draw screen on top and write the instructions
    canvas.create_rectangle(x_screen,y_screen,x_screen+length_screen,y_screen+width_screen,color_screen)
    canvas.create_text(x_screen+length_screen/2,y_screen+width_screen/2,message,anchor="center",font_size=30,color=color_text,font="Verdana")


def draw_button_roll(canvas,x_button_roll,y_button_roll,length_button_roll,width_button_roll,color_button_roll,color_text_button_roll):
    message='ROLL THE DICE'
    canvas.create_rectangle(x_button_roll,y_button_roll,x_button_roll+length_button_roll,y_button_roll+width_button_roll,color_button_roll)
    canvas.create_text(x_button_roll+length_button_roll/2,y_button_roll+width_button_roll/2,message,anchor="center",font_size=20,color=color_text,font="Verdana")


def draw_button_end(canvas,x_button_end,y_button_end,length_button_end,width_button_end,color_button_end,color_text_button_end):
    message='END TURN'
    canvas.create_rectangle(x_button_end,y_button_end,x_button_end+length_button_end,y_button_end+width_button_end,color_button_end)
    canvas.create_text(x_button_end+length_button_end/2,y_button_end+width_button_end/2,message,anchor="center",font_size=20,color=color_text,font="Verdana")


def draw_piece(canvas,x_center_piece,y_center_piece,size_piece,color):
    "draw one piece (little circle)" 
    x1 = x_center_piece - size_piece/2
    x2 = x_center_piece + size_piece/2
    y1 = y_center_piece - size_piece/2
    y2 = y_center_piece + size_piece/2
    piece = canvas.create_oval(x1,y1,x2,y2,color)
    return piece


def draw_pieces(canvas,players,colors,boxes_coordinates,size_piece):
    "draw all the player's pieces in box 0"
    n=len(players)
    
    if n==2:
        pieces=[0,0]     #list with the id of the draw of the pieces
        pieces[0]=draw_piece(canvas,boxes_coordinates[0][0],boxes_coordinates[0][1]-0.25*box_height,size_piece,colors[0])
        pieces[1]=draw_piece(canvas,boxes_coordinates[0][0],boxes_coordinates[0][1]+0.25*box_height,size_piece,colors[1])

    if n==3:
        pieces=[0,0,0] 
        pieces[0]=draw_piece(canvas,boxes_coordinates[0][0],boxes_coordinates[0][1]-0.3*box_height,size_piece,colors[0])
        pieces[1]=draw_piece(canvas,boxes_coordinates[0][0],boxes_coordinates[0][1],size_piece,colors[1])
        pieces[2]=draw_piece(canvas,boxes_coordinates[0][0],boxes_coordinates[0][1]+0.3*box_height,size_piece,colors[2])

    if n==4:
        pieces=[0,0,0,0] 
        pieces[0]=draw_piece(canvas,boxes_coordinates[0][0],boxes_coordinates[0][1]-0.375*box_height,size_piece,colors[0])
        pieces[1]=draw_piece(canvas,boxes_coordinates[0][0],boxes_coordinates[0][1]-0.125*box_height,size_piece,colors[1])
        pieces[2]=draw_piece(canvas,boxes_coordinates[0][0],boxes_coordinates[0][1]+0.125*box_height,size_piece,colors[2])
        pieces[3]=draw_piece(canvas,boxes_coordinates[0][0],boxes_coordinates[0][1]+0.375*box_height,size_piece,colors[3])    

    return pieces


def create_player_in_boxes(n,N):
    "create a list with the number of players in any box"
    player_in_boxes  = [0]*N
    player_in_boxes[0] = n
    return player_in_boxes


def move_piece(canvas,p,box1,box2,size_piece,boxes_coordinates,player_in_boxes,portals,pieces,players,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score,players_names,winner,portal_random):
    "move piece according to dice roll"
    "this function is inside function 'player turn' and 'pc_turn'"

    player_in_boxes[box1] -= 1    #update list 'player_in_boxes'
    player_in_boxes[box2] += 1 

    #move piece to the center of the starting box (if there is more than one piece)
    move_piece_to_center_of_box(canvas,p,box1,size_piece,boxes_coordinates,pieces)

    #move piece to the arriving box 
    box_b=box1+1
    while box_b <= box2:
        move_piece_to_next_box(canvas,p,box_b,size_piece,boxes_coordinates,pieces)    #move piece one box
        box_b +=1
    
    #move piece from the center of the arriving box (if there is more than one piece)
    move_piece_from_center_of_box(canvas,p,box2,size_piece,player_in_boxes,pieces)

    #move piece through portals (if there is one in the arriving box)
    if box2 == portals[0][0] or box2 == portals[0][1] or box2 == portals[1][0] or box2 == portals[1][1] or box2 == portal_random:
        boxportal1 = box2
        
        if box2 == portals[0][0]:
            boxportal2 = portals[0][1]

        if box2 == portals[0][1]:
            boxportal2 = portals[0][0]

        if box2 == portals[1][0]:
            boxportal2 = portals[1][1]

        if box2 == portals[1][1]:
            boxportal2 = portals[1][0]

        if box2 == portal_random:        #if is the random portal
            boxportal2 = random.choice((portals[0][0],portals[0][1],portals[1][0],portals[1][1]))

        move_through_portal(canvas,p,boxportal1,boxportal2,size_piece,player_in_boxes,boxes_coordinates,pieces)
        box2 = boxportal2
    
    scores[p] = min(box2,N-1)   #update list 'scores'. It can't be higher than the number of boxes 
    draw_score(canvas,players,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score)
    
    if scores[p] == N-1:                 #if a player arrives to the final box, there is a winner (inside funtion 'user_turn' or 'pc_turn', stop the loop of turns.)
        winner[0] = players_names[p]


def move_piece_to_center_of_box(canvas,p,box1,size_piece,boxes_coordinates,pieces):
    "when there are 2+ players in the starting box"
    y_piece=math.floor(canvas.get_top_y(pieces[p])+size_piece/2)

    while y_piece > boxes_coordinates[box1][1]:    #if piece is above the center of the box
        canvas.move(pieces[p],0,-1)
        pause(DELAY)
        y_piece=math.floor(canvas.get_top_y(pieces[p])+size_piece/2)  #we use floor, because the pixels are int, and the result can be float
    
    while y_piece < boxes_coordinates[box1][1]:  #if the piece is below the center of the box
        canvas.move(pieces[p],0,1)
        pause(DELAY)
        y_piece=math.floor(canvas.get_top_y(pieces[p])+size_piece/2)
    

def move_piece_from_center_of_box(canvas,p,box2,size_piece,player_in_boxes,pieces):
    "when there are 2+ players in the arriving box"

    #position depends in how many players there are in box
    if player_in_boxes[box2]==2:
        for i in range(round(0.2*box_height)):
            canvas.move(pieces[p],0,1)
            pause(DELAY)
    
    if player_in_boxes[box2]==3:
        for i in range(round(0.2*box_height)):
            canvas.move(pieces[p],0,-1)
            pause(DELAY)

    if player_in_boxes[box2]==4:
        for i in range(round(0.4*box_height)):
            canvas.move(pieces[p],0,1)
            pause(DELAY)


def move_piece_to_next_box(canvas,p,box_b,size_piece,boxes_coordinates,pieces):
    "move pieces to the next box, pixel by pixel"
    x_piece = math.floor(canvas.get_left_x(pieces[p])+size_piece/2)         #current cordinates of piece (it uses floor() because result of calculation is nt necessary "int" number)    
    y_piece = math.floor(canvas.get_top_y(pieces[p])+size_piece/2)

    if y_piece == boxes_coordinates[box_b][1] and x_piece < boxes_coordinates[box_b][0]:     #next box at right
        for i in range(box_width):
            canvas.move(pieces[p],1,0)
            pause(DELAY)

    if y_piece == boxes_coordinates[box_b][1] and x_piece > boxes_coordinates[box_b][0]:    #next box at left
        for i in range(box_width):
            canvas.move(pieces[p],-1,0)
            pause(DELAY)
    
    if x_piece == boxes_coordinates[box_b][0]:                                              #next box below
        for i in range(box_height):
            canvas.move(pieces[p],0,1)
            pause(DELAY)


def move_through_portal(canvas,p,boxportal1,boxportal2,size_piece,player_in_boxes,boxes_coordinates,pieces):
    "used in function move_piece, when arriving box is a portal"
    player_in_boxes[boxportal1] -= 1                               #update player_in_boxes
    player_in_boxes[boxportal2] += 1 

    new_x=round(boxes_coordinates[boxportal2][0] - size_piece/2)   #coordinates of arriving box
    new_y=round(boxes_coordinates[boxportal2][1] - size_piece/2)
    canvas.moveto(pieces[p],new_x,new_y)                           #move piece

    move_piece_from_center_of_box(canvas,p,boxportal2,size_piece,player_in_boxes,pieces)    #when there is more than 1 piece in the arriving box


def player_turn(p,players,players_names,canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text,x_button_roll,y_button_roll,length_button_roll,width_button_roll,x_button_end,y_button_end,length_button_end,width_button_end,x_dice,y_dice,size_dice,size_piece,boxes_coordinates,player_in_boxes,portals,pieces,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score,little_dices_coordinates,size_little_dices,x_little_dices,y_little_dices,distance_between_little_dices,winner,points_for_fab_five,portal_random,colors):
    "ask for player's input, and move the piece (through function 'move_piece')"

    "upload screen on the top" 
    message=(f"{players_names[p].upper()}'S TURN")
    draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,colors[p])
    canvas.create_rectangle(x_little_dices,y_little_dices,x_little_dices+5*(size_little_dices+distance_between_little_dices),y_little_dices+size_little_dices)
    
    "coordinates of the button's limits"
    x1_roll = x_button_roll
    x2_roll = x_button_roll + length_button_roll
    y1_roll = y_button_roll
    y2_roll = y_button_roll + width_button_roll 

    x1_end = x_button_end
    x2_end = x_button_end + length_button_end
    y1_end = y_button_end
    y2_end = y_button_end + width_button_end 

    rolls=0             #number of rolls in turn
    numbers_in_turn=[]  #list with the obtained numbers in turn
    fab_five=False      #it's True if the player gets a Fab Five
    succesful_turn=False  #variable that will indicate if turn is succesful
    

    while True:
        clicks = canvas.get_new_mouse_clicks()        #save the coordinates of the clicks
        
        #solution of clicks-bug by chat gpt      
        if not clicks:              
            continue
        if clicks[0] is None:
            continue

        x = clicks[0][0]
        y = clicks[0][1]

        "if press 'rolls' button"
        if x>=x1_roll and x<=x2_roll and y>=y1_roll and y<=y2_roll:    
            rolls +=1
            number = roll_dice(canvas,x_dice,y_dice,size_dice)

            if number in numbers_in_turn:           #if get a repeated number
                draw_dice(canvas,little_dices_coordinates[rolls-1][0],little_dices_coordinates[rolls-1][1],size_little_dices,number)
                message = 'Repeated number'
                draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text)
                pause(2)
                succesful_turn = False
                break
            else:
                numbers_in_turn.append(number)      #if get a new number
                draw_dice(canvas,little_dices_coordinates[rolls-1][0],little_dices_coordinates[rolls-1][1],size_little_dices,number)   #draw little dices
                            
                if len(numbers_in_turn) == 5:       #if get a Fab Five
                    fab_five = True
                    succesful_turn = True
                    break

        "if press 'end turn' before the first roll (not allowed)"                   
        if x>=x1_end and x<=x2_end and y>=y1_end and y<=y2_end and rolls==0:        
            message = 'Roll at least once'
            draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text)
            pause(0.5)    #time to watch the message
            message=(f"{players_names[p].upper()}'S TURN")
            draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text)

        "if press 'end turn' button"
        if x>=x1_end and x<=x2_end and y>=y1_end and y<=y2_end and rolls!=0:
                succesful_turn = True
                break

    if succesful_turn:                      #if succesful turn
        points=sum(numbers_in_turn)         #sum points
    
        if fab_five:                        #only if get a Fab Five
            points += points_for_fab_five
            message = 'FAB FIVE!!!'
            draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text)

        "move piece"    
        box1=scores[p]                          
        box2aux=scores[p]+points
        box2=min(box2aux,N-1)       #can't move further than last box
        move_piece(canvas,p,box1,box2,size_piece,boxes_coordinates,player_in_boxes,portals,pieces,players,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score,players_names,winner,portal_random)


def pc_turn(p,players,players_names,canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text,x_dice,y_dice,size_dice,size_piece,boxes_coordinates,player_in_boxes,portals,pieces,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score,little_dices_coordinates,size_little_dices,x_little_dices,y_little_dices,distance_between_little_dices,winner,points_for_fab_five,portal_random,colors):
    
    "upload screen" 
    message=("PC'S TURN")
    draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,colors[p])
    canvas.create_rectangle(x_little_dices,y_little_dices,x_little_dices+5*(size_little_dices+distance_between_little_dices),y_little_dices+size_little_dices)   
   
    rolls=0             #number of rolls in turn
    numbers_in_turn=[]  #list with the obtained numbers in turn
    fab_five=False      #it's True if the player gets a Fab Five
    succesful_turn=False  #variable that will indicate if turn is succesful
    rand=random.random()  #random number that define number of max roll of PC

    "actions depending of random number. Never rolls 4 times, to risk to get a Fab 5 (unless with 4 rolls arrive to the last box or a fovarable portal)"
    if rand < 0.4:        
        max_rolls=2
    elif rand < 0.8:
        max_rolls=3
    else:
        max_rolls=5
    
    for i in range(max_rolls):
            #if it can arrive to the last box with the current rolls, stop rolling (to win the game)
            if sum(numbers_in_turn) >= N-1 - scores[p]:        
                succesful_turn = True
                break
            
            #if can arrive to a favorable portal with the current rolls, stop rolling (to get the portal)
            if rolls > 0 and (sum(numbers_in_turn) + scores[p] == portals[0][0] or sum(numbers_in_turn) + scores[p] == portals[1][0]):   
                succesful_turn = True                     
                break
    
            rolls +=1
            number = roll_dice(canvas,x_dice,y_dice,size_dice)   #roll the dice
            
            if number in numbers_in_turn:           #if get a repeated number -> stop the loop 
                draw_dice(canvas,little_dices_coordinates[rolls-1][0],little_dices_coordinates[rolls-1][1],size_little_dices,number)
                message = 'Repeated number'
                draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text)
                succesful_turn = False
                pause(1)
                break
            else:
                numbers_in_turn.append(number)      #if get a new number -> contunue in loop
                #draw little dices
                draw_dice(canvas,little_dices_coordinates[rolls-1][0],little_dices_coordinates[rolls-1][1],size_little_dices,number)
                pause(1) #to wait between rolls                      

                if len(numbers_in_turn) == 5:       #if get a Fab Five -> stop the loop
                    fab_five = True
                    succesful_turn = True
                    break

    if len(numbers_in_turn) == rolls:
        succesful_turn = True    

    if succesful_turn:                      #if succesful turn
        points=sum(numbers_in_turn)         #sum points
    
        if fab_five:                        #if get a Fab Five -> extra ponts and show message
            points += points_for_fab_five
            message = 'FAB FIVE!!!'
            draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text)

        "move piece"
        box1=scores[p]                          
        box2aux=scores[p]+points
        box2=min(box2aux,N-1)                   #can't move further than last box
        move_piece(canvas,p,box1,box2,size_piece,boxes_coordinates,player_in_boxes,portals,pieces,players,scores,N,x_score,y_score,length_score,width_score,separation_between_players,separation_name_score,players_names,winner,portal_random)


def roll_dice(canvas,x_dice,y_dice,size_dice):
    "give the random number of the roll and draw the dice. used in functions 'player_turn' and 'pc_turn' "
    number = random.randint(1,6)
    draw_dice(canvas,x_dice,y_dice,size_dice,number)
    return number


def end_game(p,canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text,players_names,game,ON,x_button_roll,y_button_roll,length_button_roll,x_button_end,length_button_end,width_button_roll,color_button_roll,y_button_end,width_button_end,color_button_end):
    "show winner's message and ask for a new match"

    "show winner's message"
    message=(f"{players_names[p].upper()} WINS!!! ")
    draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,message,color_screen,color_text)
    pause(3)

    canvas.get_new_mouse_clicks() #clean old clicks during pause() (solution by chat gpt)

    "ask for a new match"
    draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,'Do you want to play again?',color_screen,color_text)   #show 1st question
    
    message='YES'  #create 'YES' button
    canvas.create_rectangle(x_button_roll,y_button_roll,x_button_roll+length_button_roll,y_button_roll+width_button_roll,color_button_roll)
    canvas.create_text(x_button_roll+length_button_roll/2,y_button_roll+width_button_roll/2,message,anchor="center",font_size=20,color=color_text,font="Verdana")

    message='NO'  #create 'NO' button
    canvas.create_rectangle(x_button_end,y_button_end,x_button_end+length_button_end,y_button_end+width_button_end,color_button_end)
    canvas.create_text(x_button_end+length_button_end/2,y_button_end+width_button_end/2,message,anchor="center",font_size=20,color=color_text,font="Verdana")

    #coordinates of the button's limits
    x1_yes = x_button_roll
    x2_yes = x_button_roll + length_button_roll
    y1_yes = y_button_roll
    y2_yes = y_button_roll + width_button_roll 

    x1_no = x_button_end
    x2_no = x_button_end + length_button_end
    y1_no = y_button_end
    y2_no = y_button_end + width_button_end 

    while True:
        clicks = canvas.get_new_mouse_clicks()        #save the coordinates of the clicks
        
        #solution of clicks-bug by chat gpt
        if not clicks:                              
            continue
        if clicks[0] is None:
            continue

        x = clicks[0][0]
        y = clicks[0][1]

        "if press 'YES' button (1st question)"
        if x>=x1_yes and x<=x2_yes and y>=y1_yes and y<=y2_yes:
            draw_screen(canvas,x_screen,y_screen,length_screen,width_screen,'Do you want to repeat players?',color_screen,color_text)   #go to 2nd question

            while True:
                clicks = canvas.get_new_mouse_clicks()        #save the coordinates of the clicks
        
                #solution of clicks-bug by chat gpt
                if not clicks:                              
                    continue
                if clicks[0] is None:
                    continue

                x = clicks[0][0]
                y = clicks[0][1]
            
                "if press 'YES' button (2nd question)"
                if x>=x1_yes and x<=x2_yes and y>=y1_yes and y<=y2_yes:
                    game = True                                 #continue in both loops (continue in the board) 
                    ON = True
                    return game, ON

                "if press 'NO' button (2nd question)"
                if x>=x1_no and x<=x2_no and y>=y1_no and y<=y2_no:
                    game = False                                #return to instructions
                    ON = True
                    return game, ON

        "if press 'NO' button (1st question)"
        if x>=x1_no and x<=x2_no and y>=y1_no and y<=y2_no:        
            game = False                                      #go outside both loops (show goodbye msg)
            ON = False    
            return game, ON   


def goodbye_msg(canvas):
    message="THANKS FOR PLAYING!"
    canvas.clear()
    canvas.create_rectangle(0,0,CANVAS_WIDTH,CANVAS_HEIGHT,"black")
    canvas.create_text(CANVAS_WIDTH/2,CANVAS_HEIGHT/2,message,font='Impact',font_size=80,color='yellow',anchor='center')


def intro(canvas):
    "show 'FAB 5' for 3 seconds at the beginning"
    canvas.create_rectangle(0,0,CANVAS_WIDTH,CANVAS_HEIGHT,"black")
    draw_logo(canvas,CANVAS_WIDTH*0.55,CANVAS_HEIGHT/2,140)
    pause(3)    


def instructions(canvas):
    "display instructions and ask for user's input"

    canvas.clear()
    canvas.create_rectangle(0,0,CANVAS_WIDTH,CANVAS_HEIGHT,"black")
    
    "show instructions"
    font_size=18
    font_size_title=40
    y1=CANVAS_WIDTH*0.12
    title='INSTRUCTIONS'
    text=[]
    text.append('"Fab 5" is a classic roll-and-move game, ')
    text.append('where the goal is to reach the last square by rolling the die.')
    text.append('')
    text.append('You can roll the die as many times as you want on your turn, ')
    text.append("but if the number on the die is repeated, you don't advance.")
    text.append('')
    text.append('If on your turn you manage to roll the die 5 times (without repeating a number), ')
    text.append(f'you get a "FAB 5", and you advance {points_for_fab_five} extra spaces.')
    text.append('')
    text.append('If you land exactly on a portal during a turn, ')
    text.append('you travel to the other side (a portal with the same colors).')
    text.append('Portals work in both directions.')
    text.append('If you land on the "random portal" (portal with a "?" sign in the center), ')
    text.append('you are randomly transported to any other portal.')
    text.append('')
    text.append('You can play in "single player" mode (against the computer), ')
    text.append('or in "multiplayer" mode (up to 4 players).')
    text.append('In multiplayer mode, the order of the players is random.')
    text.append('')
    text.append("When you're ready to play,")
    text.append('click anywhere on the screen.')
 
    canvas.create_text(CANVAS_WIDTH/2,y1-font_size_title-10,text=title,font='Impact',font_size=font_size_title,color='red',anchor='c') 
    for i in range(len(text)):
        if i==19 or i==20:
            canvas.create_text(CANVAS_WIDTH/2,y1+i*1.3*font_size,text[i].upper(),font='Arial',font_size=font_size,color='yellow',anchor='c') 
        else:
            canvas.create_text(CANVAS_WIDTH/2,y1+i*1.3*font_size,text[i].upper(),font='Arial',font_size=font_size,color='white',anchor='c')   
    
    "draw logo"
    x_logo = 90
    y_logo = 50
    size_logo = 30        
    draw_logo(canvas,x_logo,y_logo,size_logo)

    "wait for a click, so the player can read the instructions"
    canvas.get_new_mouse_clicks()            #discard old clicks
    while canvas.get_new_mouse_clicks()==[]:
        pass

    "ask for user's input (dialog windows)"
    mode = canvas.ask_choice('Select game mode:', ['Single player\n(vs. computer)', 'Multiplayer'], title='FAB 5') + 1

    if mode==1:                             #single player
        name=ask_name(canvas,'Write your name:',['PC'])
        n=2
        players_names=[name,'PC']

    if mode==2:                           #multiplayer
        n = canvas.ask_choice('Select the number of players:', ['2', '3', '4'], title='FAB 5') + 2

        players_names=[]
        for i in range(n):
            name=ask_name(canvas,f'Write name of player {i+1}:',players_names)
            players_names.append(name)

    canvas.clear()
    return mode,n,players_names   


def ask_name(canvas,prompt,taken_names):
    "ask for a player's name until it meets the conditions"
    message=prompt
    while True:
        name=canvas.ask_text(message,title='FAB 5')
        if name=='':
            message='The name cannot be empty. You have to choose a name:'
        elif name=='None':
            message="'None' is a reserved name. You have to choose another name:"
        elif name in taken_names:
            if name=='PC':
                message="'PC' is a reserved name. You have to choose another name:"
            else:
                message=f'{name} has already chosen. You have to choose another name:'
        elif len(name)>9:
            message='The maximum number of characters is 9. You have to choose another name:'
        else:
            return name


def draw_logo(canvas,x1,y1,size):
    canvas.create_text(x1,y1,'FAB',font='Jokerman',font_size=size,color='yellow',anchor='e')
    canvas.create_text(x1,y1,'5',font='Ravie',font_size=round(size*25/14),color='red',anchor='w')


if __name__ == '__main__':
    main()