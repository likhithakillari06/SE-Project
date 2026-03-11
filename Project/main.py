# main.py
import pygame
import sys
import random
import os
from settings import *
from logic import Deck, ArtDealer, TeacherAnalytics

pygame.init()
pygame.mixer.init()

# Set up the window to be RESIZABLE
window = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("The Art Dealer Game")

# Virtual surface for scaling
base_surface = pygame.Surface((WIDTH, HEIGHT))

clock = pygame.time.Clock()

# --- FONT FAMILY ---
font_family = "Segoe Print" 
font = pygame.font.SysFont(font_family, 24)
title_font = pygame.font.SysFont(font_family, 40, bold=True)
huge_font = pygame.font.SysFont(font_family, 50, bold=True)

# Load Background
try:
    if os.path.exists("background.jpg"):
        bg_image = pygame.image.load("background.jpg").convert()
    elif os.path.exists("background.png"):
        bg_image = pygame.image.load("background.png").convert()
    else:
        bg_image = None
    if bg_image:
        bg_image = pygame.transform.smoothscale(bg_image, (WIDTH, HEIGHT))
except pygame.error:
    bg_image = None

class Button:
    def __init__(self, x, y, w, h, text, color=BLUE, border_radius=8):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.border_radius = border_radius

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=self.border_radius)
        # Stylish shadow/border
        pygame.draw.rect(surface, BLACK, self.rect, width=2, border_radius=self.border_radius)
        
        text_surf = font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

class Balloon:
    def __init__(self):
        self.x = random.randint(50, WIDTH - 250)
        self.y = HEIGHT + random.randint(10, 100)
        self.speed = random.uniform(2, 5)
        self.color = random.choice([RED, BLUE, YELLOW, WHITE])

    def move_and_draw(self, surface):
        self.y -= self.speed
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), 20)
        pygame.draw.line(surface, WHITE, (int(self.x), int(self.y)+20), (int(self.x), int(self.y)+50), 2)

def draw_text(text, font_type, color, surface, x, y, align="center"):
    textobj = font_type.render(text, True, color)
    textrect = textobj.get_rect()
    if align == "center": textrect.center = (x, y)
    elif align == "left": textrect.topleft = (x, y)
    elif align == "right": textrect.topright = (x, y)
    surface.blit(textobj, textrect)

def draw_text_with_shadow(text, font_type, color, surface, x, y, align="center"):
    """Draws text with a thick black shadow offset for readability on any background."""
    shadow_color = BLACK
    # Draw thicker shadow for extra visibility
    draw_text(text, font_type, shadow_color, surface, x+2, y+2, align)
    draw_text(text, font_type, shadow_color, surface, x-1, y-1, align)
    # Draw Main Text on top
    draw_text(text, font_type, color, surface, x, y, align)

def main():
    global window
    state = "WELCOME" 
    deck = Deck()
    dealer = None
    analytics = TeacherAnalytics()
    
    current_cards = []
    message = "Welcome to the Art Dealer Game!"
    guesses_left = 3
    balloons = []
    
    # UI Buttons 
    play_btn = Button(WIDTH//2 - 250, 600, 500, 70, "Let's Play the Game  ➔", color=(200, 50, 50), border_radius=35)
    
    quit_btn = Button(WIDTH - 190, 20, 170, 50, "Quit Game", color=(200, 50, 50))
    stats_btn = Button(WIDTH - 380, 20, 170, 50, "View Stats", color=(100, 100, 100))
    
    back_btn = Button(20, 60, 130, 50, "<- Back", color=(100, 100, 100))
    
    tier_buttons = [Button(WIDTH//2 - 200, 250 + i*80, 400, 60, t) for i, t in enumerate(TIERS)]
    draw_btn = Button(50, 450, 220, 60, "Draw 4 Cards", YELLOW)
    draw_btn.color = (200, 150, 0)
    
    guess_buttons = []
    pvp_setup_buttons = []
    current_stats = {}

    running = True
    while running:
        if bg_image:
            base_surface.blit(bg_image, (0, 0))
        else:
            base_surface.fill(BG_GREEN)

        actual_w, actual_h = window.get_size()
        raw_mouse_x, raw_mouse_y = pygame.mouse.get_pos()
        virtual_mouse_x = int(raw_mouse_x * (WIDTH / actual_w))
        virtual_mouse_y = int(raw_mouse_y * (HEIGHT / actual_h))
        mouse_pos = (virtual_mouse_x, virtual_mouse_y)
        clicked = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                window = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicked = True

        draw_text_with_shadow("New Group 1", font, WHITE, base_surface, 20, 5, "left")

        # --- STATE: WELCOME SCREEN ---
        if state == "WELCOME":
            draw_text_with_shadow("Welcome Group New Group 1", huge_font, YELLOW, base_surface, WIDTH//2, 220)
            draw_text_with_shadow("Created By:", title_font, WHITE, base_surface, WIDTH//2, 320)
            draw_text_with_shadow("Likhitha Killari", font, WHITE, base_surface, WIDTH//2, 380)
            draw_text_with_shadow("Sreeja Keshetty", font, WHITE, base_surface, WIDTH//2, 420)
            draw_text_with_shadow("Spandana Peravali", font, WHITE, base_surface, WIDTH//2, 460)
            
            play_btn.draw(base_surface)
            if clicked and play_btn.is_clicked(mouse_pos):
                state = "MENU"
                
            quit_btn.draw(base_surface)
            if clicked and quit_btn.is_clicked(mouse_pos):
                running = False

        # --- STATE: MAIN MENU (MODES) ---
        elif state == "MENU":
            stats_btn.draw(base_surface)
            if clicked and stats_btn.is_clicked(mouse_pos):
                current_stats = analytics.get_summary_stats()
                state = "STATS"
                
            quit_btn.draw(base_surface)
            if clicked and quit_btn.is_clicked(mouse_pos):
                running = False

            draw_text_with_shadow("Select Game Mode", title_font, WHITE, base_surface, WIDTH//2, 160)
            
            for btn in tier_buttons:
                btn.draw(base_surface)
                if clicked and btn.is_clicked(mouse_pos):
                    if btn.text == "PvP (Extra Credit)":
                        state = "PVP_SETUP"
                        # FIX: Make sure the temp dealer is properly identified as PvP
                        dealer_temp = ArtDealer("PvP (Extra Credit)") 
                        pvp_setup_buttons = [Button(WIDTH//2 - 250, 180 + i*70, 500, 50, p) for i, p in enumerate(dealer_temp.available_patterns.keys())]
                    else:
                        dealer = ArtDealer(btn.text)
                        deck = Deck()
                        guesses_left = 3
                        current_cards = []
                        message = f"Tier: {btn.text}. Find the secret rule!"
                        
                        guess_buttons = []
                        for i, p in enumerate(dealer.available_patterns.keys()):
                            col = i % 4
                            row = i // 4
                            guess_buttons.append(Button(70 + (col * 320), 660 + (row * 75), 300, 50, p))
                            
                        state = "PLAYING"

        # --- STATE: STATS DASHBOARD ---
        elif state == "STATS":
            back_btn.draw(base_surface)
            if clicked and back_btn.is_clicked(mouse_pos):
                state = "MENU"
                
            draw_text_with_shadow("Teacher Analytics & Stats", huge_font, YELLOW, base_surface, WIDTH//2, 80)

            pygame.draw.rect(base_surface, GRAY, (WIDTH//2 - 450, 160, 900, 500), border_radius=20)
            pygame.draw.rect(base_surface, BLACK, (WIDTH//2 - 450, 160, 900, 500), width=3, border_radius=20)
            
            draw_text("Game Tier", title_font, BLACK, base_surface, WIDTH//2 - 300, 220)
            draw_text("Games Played", title_font, BLACK, base_surface, WIDTH//2, 220)
            draw_text("Win Rate", title_font, BLACK, base_surface, WIDTH//2 + 300, 220)
            
            y_offset = 300
            for tier in TIERS:
                played = current_stats.get(tier, {}).get("played", 0)
                won = current_stats.get(tier, {}).get("won", 0)
                win_rate = f"{(won / played * 100):.1f}%" if played > 0 else "0.0%"
                
                draw_text(tier, font, BLACK, base_surface, WIDTH//2 - 300, y_offset)
                draw_text(str(played), font, BLACK, base_surface, WIDTH//2, y_offset)
                draw_text(win_rate, font, BG_GREEN if played > 0 and won/played >= 0.5 else RED, base_surface, WIDTH//2 + 300, y_offset)
                y_offset += 80

        # --- STATE: PVP SETUP ---
        elif state == "PVP_SETUP":
            back_btn.draw(base_surface)
            if clicked and back_btn.is_clicked(mouse_pos):
                state = "MENU"
                
            draw_text_with_shadow("Player 1:", title_font, YELLOW, base_surface, WIDTH//2, 100)
            draw_text_with_shadow("Secretly pick a pattern!", font, WHITE, base_surface, WIDTH//2, 140)
            
            for btn in pvp_setup_buttons:
                btn.draw(base_surface)
                if clicked and btn.is_clicked(mouse_pos):
                    # FIX: Correctly log this dealer as a PvP game so it goes to the right row in the CSV
                    dealer = ArtDealer("PvP (Extra Credit)", custom_pattern=btn.text)
                    deck = Deck()
                    guesses_left = 3
                    current_cards = []
                    message = "Player 2's turn! Find the secret rule!"
                    
                    guess_buttons = []
                    for i, p in enumerate(dealer.available_patterns.keys()):
                        col = i % 4
                        row = i // 4
                        guess_buttons.append(Button(70 + (col * 320), 660 + (row * 75), 300, 50, p))
                    state = "PLAYING"

        # --- STATE: PLAYING LOOP ---
        elif state == "PLAYING":
            back_btn.draw(base_surface)
            if clicked and back_btn.is_clicked(mouse_pos):
                state = "MENU" 
                
            draw_text_with_shadow(message, title_font, YELLOW, base_surface, WIDTH//2, 90)
            draw_text_with_shadow(f"Guesses Left: {guesses_left}", font, WHITE, base_surface, WIDTH - 130, 90)
            
            draw_btn.draw(base_surface)
            if clicked and draw_btn.is_clicked(mouse_pos):
                current_cards = deck.draw(4)
                if len(current_cards) < 4:
                    message = "Deck empty! Shuffling new deck..."
                    deck = Deck()
                else:
                    bought_status = dealer.evaluate_cards(current_cards)
                    if all(bought_status):
                        message = "WOW! Dealer bought all 4!"
                    elif any(bought_status):
                        message = "Dealer bought SOME cards. Look closely!"
                    else:
                        message = "Dealer rejected all of these."
            
            card_start_x = 320
            for i, card in enumerate(current_cards):
                c_rect = pygame.Rect(card_start_x + (i * 170), 200, 140, 200)
                pygame.draw.rect(base_surface, WHITE, c_rect, border_radius=10)
                pygame.draw.rect(base_surface, BLACK, c_rect, width=2, border_radius=10)
                c_color = RED if card.color == "Red" else BLACK
                draw_text(card.rank, title_font, c_color, base_surface, c_rect.centerx, c_rect.centery - 20)
                draw_text(card.suit, font, c_color, base_surface, c_rect.centerx, c_rect.centery + 30)

                if len(dealer.history) > 0:
                    was_bought = dealer.history[-1]['bought'][i]
                    status_text = "BOUGHT" if was_bought else "Rejected"
                    status_color = YELLOW if was_bought else WHITE
                    draw_text_with_shadow(status_text, font, status_color, base_surface, c_rect.centerx, c_rect.bottom + 25)

            if dealer.tier in ["3-5", "6-8", "PvP (Extra Credit)"]:
                hist_rect = pygame.Rect(WIDTH - 380, 130, 360, 480)
                pygame.draw.rect(base_surface, GRAY, hist_rect, border_radius=10)
                pygame.draw.rect(base_surface, BLACK, hist_rect, width=2, border_radius=10) 
                draw_text("History (Big Data)", font, BLACK, base_surface, WIDTH - 200, 160)
                
                for i, record in enumerate(dealer.history[-10:]):
                    bought_count = sum(record['bought'])
                    cards_str = ",".join([c.rank for c in record['cards']])
                    draw_text(f"{cards_str} -> {bought_count} Bought", font, BLACK, base_surface, WIDTH - 360, 210 + (i*35), "left")

            if not guess_buttons: 
                draw_text_with_shadow("Draw cards to find the rule!", font, YELLOW, base_surface, WIDTH//2, 620)
            else:
                 draw_text_with_shadow("Guess the Dealer's Secret Rule:", font, YELLOW, base_surface, 250, 620)
                 for btn in guess_buttons:
                    btn.draw(base_surface)
                    if clicked and btn.is_clicked(mouse_pos):
                        if btn.text == dealer.pattern_name:
                            message = f"CORRECT! The secret rule was: {dealer.pattern_name}!"
                            analytics.log_game(dealer.tier, dealer.pattern_name, 4-guesses_left, True)
                            balloons = [Balloon() for _ in range(40)]
                            state = "GAME_OVER"
                        else:
                            guesses_left -= 1
                            message = f"Wrong! '{btn.text}' is not the rule."
                            if guesses_left <= 0:
                                message = f"Game Over! The rule was: {dealer.pattern_name}"
                                analytics.log_game(dealer.tier, dealer.pattern_name, 3, False)
                                state = "GAME_OVER"

        # --- STATE: GAME OVER ---
        elif state == "GAME_OVER":
            s = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
            s.fill((0, 0, 0, 180))
            base_surface.blit(s, (0,0))
            
            pygame.draw.rect(base_surface, BLUE, (WIDTH//2 - 550, HEIGHT//2 - 120, 1100, 240), border_radius=20)
            pygame.draw.rect(base_surface, WHITE, (WIDTH//2 - 550, HEIGHT//2 - 120, 1100, 240), width=4, border_radius=20)
            
            draw_text(message, title_font, YELLOW, base_surface, WIDTH//2, HEIGHT//2 - 30)
            draw_text("Click anywhere to return to Menu", font, WHITE, base_surface, WIDTH//2, HEIGHT//2 + 50)
            
            for b in balloons: b.move_and_draw(base_surface)
            if clicked: state = "MENU"

        # Output the scaled image to the physical window
        scaled_surface = pygame.transform.smoothscale(base_surface, (actual_w, actual_h))
        window.blit(scaled_surface, (0, 0))
        
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()