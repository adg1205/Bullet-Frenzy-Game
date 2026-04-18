# Bullet-Frenzy-Game

Bullet Frenzy is a small 3D OpenGL shooting game built with GLUT in Python.
You play inside a square arena, move your character, shoot incoming enemies, and try to survive as long as possible.

## Game Overview

- The game renders a checkerboard arena with surrounding borders.
- A player character, enemy spheres, and bullet objects are drawn in real time.
- Enemies continuously chase the player.
- Bullets travel in the fired direction and can destroy enemies.
- The HUD displays lives, score, and missed bullets.

## Controls

- `W`: Move forward
- `S`: Move backward
- `A`: Rotate left
- `D`: Rotate right
- Left Mouse Click: Fire bullet
- Right Mouse Click: Toggle camera mode (third-person and first-person)
- Arrow Up: Increase camera height
- Arrow Down: Decrease camera height
- Arrow Left: Rotate camera left
- Arrow Right: Rotate camera right
- `C`: Toggle cheat mode
- `V`: In cheat mode + first-person, lock or unlock first-person camera view
- `R`: Restart game (especially after game over)

## Core Gameplay Logic

- The main game loop updates enemy movement, bullet movement, and collisions every frame.
- If an enemy reaches the player, player lives decrease.
- If a bullet leaves bounds without hitting, missed bullet count increases.
- Game ends if:
  - Lives reach zero, or
  - Missed bullets reach the limit.
- On enemy hit:
  - Score increases,
  - Enemy respawns at a random valid position.

## Camera System

- Third-person mode uses a rotating and height-adjustable camera.
- First-person mode places the camera near the player head and looks forward based on player rotation.
- A special freeze-view behavior is available with `V` in cheat mode.

## Summary

This is a real-time survival shooter where your objective is to move, aim, and shoot enemies while avoiding life loss and excessive missed shots.
