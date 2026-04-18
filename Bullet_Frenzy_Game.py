from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

# Configuration
GRID_LENGTH = 600
player_pos = [0, 50, 0]
player_rotation = 0
enemies = []
bullets = []
camera_mode = "third"
cheat_mode = False
auto_fire = False
score = 0
lives = 5
missed_bullets = 0
game_over = False
camera_angle = 0
camera_height = 500
camera_distance = 500
enemy_speed = 0.05
bullet_speed = 10
player_speed = 15
rotation_speed = 5
v_pressed = False
memory = []
first_person_cam_angle = 0
first_person_cam_radius = 10
first_person_cam_height = 40
first_person_cam_offset = 15
def init_enemies():
    global lives
    print(f"Remaining Player Life: {lives}")
    global enemies
    enemies = []
    for _ in range(5):
        x = random.randint(-GRID_LENGTH + 100, GRID_LENGTH - 100)
        z = random.randint(-GRID_LENGTH + 100, GRID_LENGTH - 100)
        enemies.append({
            'pos': [x, 50, z],
            'scale': 2.0,
            'scale_dir': 1
        })

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def keyboardListener(key, x, y):
    global player_pos, player_rotation, cheat_mode, auto_fire, game_over, lives, missed_bullets, score, first_person_cam_angle, v_pressed
    if game_over:
        if key == b'r':
            player_pos = [0, 50, 0]
            player_rotation = 0
            init_enemies()
            lives = 5
            missed_bullets = 0
            score = 0
            game_over = False
        return
    key = key.decode('utf-8').lower()
    if key == 'w':
        dx = math.sin(math.radians(player_rotation)) * player_speed
        dz = math.cos(math.radians(player_rotation)) * player_speed
        if (-GRID_LENGTH + 50 <= player_pos[0] + dx <= GRID_LENGTH - 50 and
                -GRID_LENGTH + 50 <= player_pos[2] + dz <= GRID_LENGTH - 50):
            player_pos[0] += dx
            player_pos[2] += dz
    elif key == 's':
        dx = math.sin(math.radians(player_rotation)) * player_speed
        dz = math.cos(math.radians(player_rotation)) * player_speed
        # Check boundaries before moving
        if (-GRID_LENGTH + 50 <= player_pos[0] - dx <= GRID_LENGTH - 50 and
                -GRID_LENGTH + 50 <= player_pos[2] - dz <= GRID_LENGTH - 50):
            player_pos[0] -= dx
            player_pos[2] -= dz
    elif key == 'd':
        player_rotation -= rotation_speed
        first_person_cam_angle = (first_person_cam_angle + rotation_speed) % 360
    elif key == 'a':
        player_rotation += rotation_speed
        first_person_cam_angle = (first_person_cam_angle - rotation_speed) % 360
    elif key == 'c':
        cheat_mode = not cheat_mode
    elif key == 'v' and cheat_mode and camera_mode == "first":
        v_pressed = not v_pressed

    elif key == 'r':
        player_pos = [0, 50, 0]
        player_rotation = 0
        init_enemies()
        lives = 5
        missed_bullets = 0
        score = 0
        game_over = False
    player_rotation %= 360

def specialKeyListener(key, x, y):
    global camera_angle, camera_height
    if key == GLUT_KEY_UP:
        camera_height += 10
    elif key == GLUT_KEY_DOWN:
        camera_height -= 10
    elif key == GLUT_KEY_LEFT:
        camera_angle -= 5
    elif key == GLUT_KEY_RIGHT:
        camera_angle += 5
    camera_angle %= 360

def mouseListener(button, state, x, y):
    global camera_mode, bullets
    if game_over:
        return
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        print("Player Bullet Fired!")
        dx = math.sin(math.radians(player_rotation))
        dz = math.cos(math.radians(player_rotation))
        bullets.append({
            'pos': [player_pos[0], player_pos[1] + 50, player_pos[2]],
            'dir': (dx, 0, dz),
            'active': True
        })
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        camera_mode = "first" if camera_mode == "third" else "third"



def setupCamera():
    global v_pressed, memory
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(120, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    if camera_mode == "third":
        x = camera_distance * math.sin(math.radians(camera_angle))
        z = camera_distance * math.cos(math.radians(camera_angle))
        y = camera_height
        gluLookAt(x, y, z, 0, 0, 0, 0, 1, 0)
    else:
        if not v_pressed:
            head_pos = [
                player_pos[0],
                player_pos[1] + 110,  # Head is at y=110
                player_pos[2]
            ]

            orbit_angle = player_rotation + first_person_cam_angle + 180  # Add 180 to face forward

            cam_x = head_pos[0] + first_person_cam_radius * math.cos(math.radians(orbit_angle))
            cam_y = head_pos[1] + first_person_cam_height
            cam_z = head_pos[2] + first_person_cam_radius * math.sin(math.radians(orbit_angle))

            look_ahead = 100
            look_x = player_pos[0] + math.sin(math.radians(player_rotation)) * look_ahead
            look_z = player_pos[2] + math.cos(math.radians(player_rotation)) * look_ahead

            memory = [cam_x, cam_y, cam_z, look_x, head_pos[1], look_z]

            gluLookAt(
                cam_x, cam_y, cam_z,
                look_x, head_pos[1], look_z,
                0, 1, 0
            )
        else:
            gluLookAt(
                memory[0], memory[1], memory[2],
                memory[3], memory[4], memory[5],
                0, 1, 0
            )


targeted_enemies = set()
last_shot_time = 0

def idle():
    global enemies, bullets, score, lives, missed_bullets, game_over, player_rotation, targeted_enemies, last_shot_time

    if game_over:
        return
    for enemy in enemies:
        dx = player_pos[0] - enemy['pos'][0]
        dz = player_pos[2] - enemy['pos'][2]
        distance = math.hypot(dx, dz)
        if distance > 0:
            speed = enemy_speed / distance
            #speed = enemy_speed
            enemy['pos'][0] += dx * speed
            enemy['pos'][2] += dz * speed
        enemy['scale'] += 0.02 * enemy['scale_dir']
        if enemy['scale'] > 3.0 or enemy['scale'] < 1.8:
            enemy['scale_dir'] *= -1
        if distance < 50:
            lives -= 1
            print(f"Remaining Player Life: {lives}")
            if lives <= 0:
                game_over = True
            enemy['pos'][0] = random.randint(-GRID_LENGTH + 100, GRID_LENGTH - 100)
            enemy['pos'][2] = random.randint(-GRID_LENGTH + 100, GRID_LENGTH - 100)
    for bullet in bullets[:]:
        if not bullet['active']:
            continue
        bullet['pos'][0] += bullet['dir'][0] * bullet_speed
        bullet['pos'][1] += bullet['dir'][1] * bullet_speed
        bullet['pos'][2] += bullet['dir'][2] * bullet_speed
        if (abs(bullet['pos'][0]) > GRID_LENGTH or
            abs(bullet['pos'][2]) > GRID_LENGTH or
            bullet['pos'][1] < 0):
            missed_bullets += 1
            print(f"Bullet missied: {missed_bullets}")
            bullets.remove(bullet)
            if missed_bullets >= 10:
                game_over = True
            continue
        hit_enemy = None
        for enemy in enemies:
            dx = bullet['pos'][0] - enemy['pos'][0]
            dz = bullet['pos'][2] - enemy['pos'][2]
            distance = math.hypot(dx, dz)
            if distance < 30:
                hit_enemy = enemy
                break
        if hit_enemy:
            score += 1
            bullets.remove(bullet)
            hit_enemy['pos'][0] = random.randint(-GRID_LENGTH + 100, GRID_LENGTH - 100)
            hit_enemy['pos'][2] = random.randint(-GRID_LENGTH + 100, GRID_LENGTH - 100)

    if cheat_mode:
        player_rotation += 2

        best_target = None
        smallest_angle = float('inf')

        for enemy in enemies:
            dx = enemy['pos'][0] - player_pos[0]
            dz = enemy['pos'][2] - player_pos[2]

            angle_to_enemy = math.degrees(math.atan2(dx, dz)) % 360

            angle_diff = abs((angle_to_enemy - player_rotation + 180) % 360 - 180)

            if angle_diff < smallest_angle:
                smallest_angle = angle_diff
                best_target = enemy

        current_time = glutGet(GLUT_ELAPSED_TIME)
        if best_target and smallest_angle < 5 and (current_time - last_shot_time) > 200:  # 200ms between shots
            dx = best_target['pos'][0] - player_pos[0]
            dz = best_target['pos'][2] - player_pos[2]
            dist = math.sqrt(dx * dx + dz * dz)
            dir_x = dx / dist
            dir_z = dz / dist

            print("Player Bullet Fired!")
            bullets.append({
                'pos': [player_pos[0], player_pos[1] + 50, player_pos[2]],
                'dir': (dir_x, 0, dir_z),  # Perfectly aimed at enemy
                'active': True
            })
            last_shot_time = current_time
    glutPostRedisplay()

def draw_player():
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], player_pos[2])
    glRotatef(player_rotation, 0, 1, 0)

    glPushMatrix()
    glColor3f(85/255.0, 107/255.0, 47/255.0)
    glTranslatef(0, 60, 0)  # Center at y=60
    glScalef(40, 80, 40)
    glutSolidCube(1)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.0, 0.0, 0.0)
    glTranslatef(0, 110, 0)
    glutSolidSphere(20, 20, 20)
    glPopMatrix()

    glPushMatrix()
    glColor3f(255/255.0, 224/255.0, 189/255.0)
    glTranslatef(25, 70, 0)
    glRotatef(90, 0, 0, 1)
    gluCylinder(gluNewQuadric(), 10, 10, 50, 20, 20)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-25, 70, 0)
    glRotatef(90, 0, 0, 1)
    gluCylinder(gluNewQuadric(), 10, 10, 50, 20, 20)
    glPopMatrix()
    #glPopMatrix()

    # Draw tapered legs (cone-like cylinders)
    glPushMatrix()
    glColor3f(0/255.0, 0/255.0, 255/255.0)
    # Right leg
    glTranslatef(12, 20, 0)
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 12, 6, 60, 20, 20)
    glPopMatrix()

    glPushMatrix()
    # Left leg
    glTranslatef(-12, 20, 0)
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 12, 6, 60, 20, 20)
    glPopMatrix()


    # Draw the gun attached to chest
    glPushMatrix()
    glColor3f(192/255.0, 192/255.0, 192/255.0)

    glTranslatef(0, 70, 15)

    # Draw tapered gun barrel
    gun_length = 60
    gun_base_radius = 8
    gun_top_radius = 3
    gluCylinder(gluNewQuadric(), gun_base_radius, gun_top_radius, gun_length, 20, 20)

    glTranslatef(0, 0, -10)
    gluCylinder(gluNewQuadric(), gun_base_radius + 5, gun_base_radius, 10, 20, 20)

    glTranslatef(0, 0, gun_length)
    glutSolidSphere(gun_top_radius, 10, 10)
    glPopMatrix()

    glPopMatrix()


def draw_player_dead():
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], player_pos[2])

    glRotatef(90, 1, 0, 0)

    glPushMatrix()
    glColor3f(85 / 255.0, 107 / 255.0, 47 / 255.0)
    glTranslatef(0, 40, 0)  # Adjusted y position since we're laying down
    glScalef(40, 80, 40)
    glutSolidCube(1)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.0, 0.0, 0.0)
    glTranslatef(0, 80, 0)
    glutSolidSphere(20, 20, 20)
    glPopMatrix()

    glPushMatrix()
    glColor3f(255 / 255.0, 224 / 255.0, 189 / 255.0)
    glTranslatef(25, 40, 0)
    glRotatef(90, 0, 0, 1)
    gluCylinder(gluNewQuadric(), 10, 10, 50, 20, 20)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-25, 40, 0)
    glRotatef(90, 0, 0, 1)
    gluCylinder(gluNewQuadric(), 10, 10, 50, 20, 20)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0 / 255.0, 0 / 255.0, 255 / 255.0)
    glTranslatef(12, 0, 0)
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 12, 6, 60, 20, 20)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-12, 0, 0)
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 12, 6, 60, 20, 20)
    glPopMatrix()

    glPushMatrix()
    glColor3f(192 / 255.0, 192 / 255.0, 192 / 255.0)
    glTranslatef(0, 40, 15)
    glRotatef(45, 0, 1, 0)
    gun_length = 60
    gun_base_radius = 8
    gun_top_radius = 3
    gluCylinder(gluNewQuadric(), gun_base_radius, gun_top_radius, gun_length, 20, 20)
    glTranslatef(0, 0, -10)
    gluCylinder(gluNewQuadric(), gun_base_radius + 5, gun_base_radius, 10, 20, 20)
    glTranslatef(0, 0, gun_length)
    glutSolidSphere(gun_top_radius, 10, 10)
    glPopMatrix()

    glPopMatrix()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    setupCamera()
    # Draw chessboard grid
    for i in range(-GRID_LENGTH, GRID_LENGTH, 100):
        for j in range(-GRID_LENGTH, GRID_LENGTH, 100):
            glBegin(GL_QUADS)
            if (i // 100 + j // 100) % 2 == 0:
                glColor3f(1, 1, 1)  # White
            else:
                glColor3f(178 / 255, 128 / 255, 242 / 255)  # RGB(178, 128, 242)
            glVertex3f(i, 0, j)
            glVertex3f(i + 100, 0, j)
            glVertex3f(i + 100, 0, j + 100)
            glVertex3f(i, 0, j + 100)
            glEnd()

    # Draw borders
    # Right border (green)
    glColor3f(0, 1, 0)  # RGB(0, 255, 0)
    glBegin(GL_QUADS)
    glVertex3f(GRID_LENGTH, 0, -GRID_LENGTH)
    glVertex3f(GRID_LENGTH, 0, GRID_LENGTH)
    glVertex3f(GRID_LENGTH, 100, GRID_LENGTH)
    glVertex3f(GRID_LENGTH, 100, -GRID_LENGTH)
    glEnd()

    # Left border (blue)
    glColor3f(0, 0, 1)  # RGB(0, 0, 255)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH, 0, -GRID_LENGTH)
    glVertex3f(-GRID_LENGTH, 0, GRID_LENGTH)
    glVertex3f(-GRID_LENGTH, 100, GRID_LENGTH)
    glVertex3f(-GRID_LENGTH, 100, -GRID_LENGTH)
    glEnd()

    # Top border (cyan)
    glColor3f(1, 1, 1)  # RGB(0, 255, 255)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH, 0, GRID_LENGTH)
    glVertex3f(GRID_LENGTH, 0, GRID_LENGTH)
    glVertex3f(GRID_LENGTH, 100, GRID_LENGTH)
    glVertex3f(-GRID_LENGTH, 100, GRID_LENGTH)
    glEnd()

    # Bottom border (white)
    glColor3f(0, 1, 1)  # White
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH, 0, -GRID_LENGTH)
    glVertex3f(GRID_LENGTH, 0, -GRID_LENGTH)
    glVertex3f(GRID_LENGTH, 100, -GRID_LENGTH)
    glVertex3f(-GRID_LENGTH, 100, -GRID_LENGTH)
    glEnd()

    if not game_over:
        draw_player()
        for enemy in enemies:
            glPushMatrix()
            glTranslatef(enemy['pos'][0], enemy['pos'][1], enemy['pos'][2])
            glScalef(enemy['scale'], enemy['scale'], enemy['scale'])
            glColor3f(1, 0, 0)
            glutSolidSphere(20, 20, 20)
            glTranslatef(0, 30, 0)
            glColor3f(0, 0, 0)
            glutSolidSphere(15, 20, 20)
            glPopMatrix()
    else:
        draw_player_dead()
    glColor3f(1, 1, 0)
    for bullet in bullets:
        glPushMatrix()
        glTranslatef(bullet['pos'][0], bullet['pos'][1], bullet['pos'][2])
        glutSolidCube(10)
        glPopMatrix()
    if not game_over:
        draw_text(10, 770, f"Player Lives Remaining: {lives}")
        draw_text(10, 750, f"Game Score: {score}")
        draw_text(10, 730, f"Player Bullet Missed: {missed_bullets}")
    if game_over:
        draw_text(10, 770, f"Game is Over. Your Score is {score}.")
        draw_text(10, 750, "Press R to restart.")
    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy")
    glEnable(GL_DEPTH_TEST)
    init_enemies()
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    main()