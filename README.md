# FAB 5

A roll-and-move board game written in Python with a graphical board (tkinter). Race to the last square, use portals to jump ahead, and try to roll a **FAB 5** for a big bonus.

Play against the computer or with up to 4 players on the same machine.

![FAB 5 screenshot](screenshot.png)

## How to play

- On your turn you can roll the die as many times as you want. Your move is the sum of the numbers you rolled.
- If you roll a number you already got in the same turn, the turn ends and you don't advance.
- If you roll 5 different numbers in a single turn, you get a **FAB 5** and advance 25 extra squares.
- If you land exactly on a portal, you travel to the other portal with the same colors. Portals work in both directions.
- If you land on the **random portal** (the one with a `?`), you are sent to a random portal.
- The first player to reach the last square (`END`) wins.

## Game modes

- **Single player:** you vs. the computer.
- **Multiplayer:** 2 to 4 players. The turn order is random.

## Requirements

- Python 3.8 or higher
- tkinter (included with Python on Windows and macOS)

On Linux, if tkinter is missing:

```bash
sudo apt install python3-tk
```

## Run it

```bash
python fab5.py
```

The game window opens and the setup questions (game mode and player names) are answered in the terminal.

## Credits

This game started as a final project for Stanford's Code in Place, where it used the course's `Canvas` graphics module. This version includes its own small `Canvas` class built on tkinter, so it runs anywhere Python does. The game logic is unchanged.
