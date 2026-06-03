import os
import json
import logging
from typing import Dict, Any, List
from PIL import Image, ImageDraw, ImageFont
from moviepy import ImageClip, concatenate_videoclips, AudioFileClip, CompositeAudioClip, ImageSequenceClip
from src.common.audio_engine import AudioEngine, BG_MUSIC_PATH

logger = logging.getLogger("IAC-Engine.VisualEngine")

class VisualEngine:
    """Renders high-conversion Instagram Carousels (PNG) and Reels (MP4) using Pillow and MoviePy."""

    @staticmethod
    def _get_fonts(size: int = 80):
        """Cross-platform font loader with standard fallbacks."""
        font_paths = [
            "arialbd.ttf",        # Windows Arial Bold
            "segoeuib.ttf",       # Windows Segoe UI Bold
            "LiberationSans-Bold.ttf", # Linux Bold
            "Helvetica-Bold.ttf"  # macOS Bold
        ]
        
        for font_name in font_paths:
            try:
                bold_font = ImageFont.truetype(font_name, size)
                return bold_font
            except OSError:
                continue
                
        # Fallback to default
        return ImageFont.load_default()

    @classmethod
    def draw_highlighted_text(cls, draw, text: str, start_x: int, start_y: int, font, line_height: int = 100):
        """Draws text line-by-line and highlights uppercase key words in neon colors (Hormozi style)."""
        words = text.split()
        lines = []
        curr_line = []
        
        # Word wrapping (max 3 words per line for massive typography impact)
        for w in words:
            curr_line.append(w)
            if len(curr_line) >= 3:
                lines.append(" ".join(curr_line))
                curr_line = []
        if curr_line:
            lines.append(" ".join(curr_line))
            
        y = start_y
        highlight_color = (255, 240, 0, 255) # Neon Yellow
        default_color = (255, 255, 255, 255) # Pure White
        
        for line in lines:
            current_x = start_x
            line_words = line.split()
            for word in line_words:
                # Highlight if uppercase and length > 2 (skips "A", "I", "TO", "ON" unless forced)
                clean_word = "".join(c for c in word if c.isalnum())
                is_highlight = clean_word.isupper() and len(clean_word) > 2 and clean_word not in ("THE", "FOR", "AND", "YOU", "ARE", "OUT", "WHY", "HOW", "OUR")
                
                color = highlight_color if is_highlight else default_color
                draw.text((current_x, y), word, fill=color, font=font)
                
                # Advance cursor by word length + space width
                word_width = draw.textlength(word + " ", font=font)
                current_x += word_width
                
            y += line_height

    @classmethod
    def render_carousel_slide(cls, slide_index: int, total_slides: int, headline: str, main_text: str, slide_type: str) -> Image.Image:
        """Draws a premium 1080x1350 Canva-style conversion slide."""
        width, height = 1080, 1350
        
        # 1. Base Canvas - Deep Dark Space Navy (Acquisition.com style)
        image = Image.new("RGBA", (width, height), (7, 10, 20, 255))
        draw = ImageDraw.Draw(image)
        
        # 2. Draw very subtle background branding grid
        grid_spacing = 135
        for x in range(0, width, grid_spacing):
            draw.line([(x, 0), (x, height)], fill=(0, 240, 255, 8), width=1)
        for y in range(0, height, grid_spacing):
            draw.line([(0, y), (width, y)], fill=(240, 0, 255, 8), width=1)
            
        # 3. Dynamic color thematic side-accents based on slide type
        # Red warning for pain point, green for solution, cyan for CTA
        accent_color = (0, 240, 255, 255) # Default Cyan
        if slide_type == "pain_point":
            accent_color = (255, 50, 50, 255) # Warning Red
        elif slide_type == "solution":
            accent_color = (0, 255, 128, 255) # Neon Green
        elif slide_type == "cta":
            accent_color = (240, 0, 255, 255) # Hot Magenta
            
        # Draw glowing neon left border line
        draw.rectangle([0, 0, 15, height], fill=accent_color)
        
        # 4. Premium typography load
        font_main = cls._get_fonts(size=82)
        font_brand = cls._get_fonts(size=36)
        font_meta = cls._get_fonts(size=28)
        
        # 5. Header branding & logo block
        draw.text((80, 80), "DOMAIN EXPANDERS", fill=(255, 255, 255, 255), font=font_brand)
        draw.text((80, 130), "AI AUTOMATION", fill=accent_color, font=font_meta)
        
        # 6. Slide Main Text (Centered vertically, taking up 70% width starting at x=80)
        # Calculate line height & vertical centering
        words_count = len(main_text.split())
        estimated_lines = (words_count + 2) // 3
        line_height = 110
        block_height = estimated_lines * line_height
        
        start_y = (height - block_height) // 2
        cls.draw_highlighted_text(draw, main_text, start_x=80, start_y=start_y, font=font_main, line_height=line_height)
        
        # 7. Progress Indicator bar (bottom of the slide)
        bar_y = 1240
        bar_width = 800
        start_x = 80
        draw.line([(start_x, bar_y), (start_x + bar_width, bar_y)], fill=(50, 60, 80, 255), width=8)
        
        # Fill active progress
        active_ratio = slide_index / total_slides
        active_width = int(bar_width * active_ratio)
        draw.line([(start_x, bar_y), (start_x + active_width, bar_y)], fill=accent_color, width=8)
        
        # Progress counter text
        draw.text((start_x + bar_width + 30, bar_y - 12), f"{slide_index}/{total_slides}", fill=(200, 210, 230, 200), font=font_meta)
        
        return image

    @classmethod
    def generate_carousel(cls, carousel_data: Dict[str, Any], output_folder: str = "output/carousels") -> List[str]:
        """Renders complete multi-slide Canva-style carousel set as PNGs."""
        os.makedirs(output_folder, exist_ok=True)
        headline = carousel_data.get("headline", "Domain Expanders Guide")
        slides = carousel_data.get("slides", [])
        total_slides = len(slides)
        
        file_paths = []
        for i, slide in enumerate(slides):
            slide_idx = slide.get("slide_index", i + 1)
            main_text = slide.get("main_text", "Direct client acquisition message.")
            slide_type = slide.get("type", "normal")
            
            img = cls.render_carousel_slide(
                slide_index=slide_idx,
                total_slides=total_slides,
                headline=headline,
                main_text=main_text,
                slide_type=slide_type
            )
            
            clean_title = "".join(c for c in headline if c.isalnum() or c in (" ", "_")).rstrip()
            clean_title = clean_title.replace(" ", "_").lower()[:30]
            filename = f"slide_{slide_idx:02d}_{clean_title}.png"
            full_path = os.path.join(output_folder, filename)
            img.save(full_path, "PNG")
            file_paths.append(full_path)
            logger.info(f"Generated Carousel Slide ({slide_type}): {full_path}")
            
        return file_paths
    @classmethod
    def draw_kinetic_text(cls, draw, text: str, t: float, duration: float, start_x: int, start_y: int, font, line_height: int = 120, accent_color=(255, 240, 0, 255)):
        """Draws caption text word-by-word matching time progress t. The active word is highlighted in neon."""
        words = text.split()
        if not words:
            return
            
        total_words = len(words)
        # Calculate active word based on time progress
        active_idx = int((t / duration) * total_words) if duration > 0 else total_words - 1
        active_idx = min(active_idx, total_words - 1)
        
        # Split into lines of max 3 words
        lines = []
        curr_line = []
        for i, w in enumerate(words):
            curr_line.append((i, w))
            if len(curr_line) >= 3:
                lines.append(curr_line)
                curr_line = []
        if curr_line:
            lines.append(curr_line)
            
        y = start_y
        for line in lines:
            current_x = start_x
            for idx, word in line:
                if idx > active_idx:
                    # Do not show future words
                    continue
                
                # Active word highlight
                is_active = (idx == active_idx)
                color = accent_color if is_active else (255, 255, 255, 255)
                
                # Draw word
                draw.text((current_x, y), word, fill=color, font=font)
                
                # Advance cursor
                word_width = draw.textlength(word + " ", font=font)
                current_x += word_width
            y += line_height

    @classmethod
    def draw_notification_box(cls, draw, x, y, width, height, title, body, icon_type="whatsapp", progress=1.0):
        """Draws iOS-style glassmorphic notifications with scale animation."""
        scale = min(progress * 1.5, 1.0)
        
        box_w = int(width * scale)
        box_h = int(height * scale)
        box_x = x + (width - box_w) // 2
        box_y = y + (height - box_h) // 2
        
        # Transparent rounded box
        draw.rounded_rectangle(
            [box_x, box_y, box_x + box_w, box_y + box_h],
            radius=24,
            fill=(20, 25, 40, 220),
            outline=(255, 255, 255, 40),
            width=2
        )
        
        if scale < 0.8:
            return
            
        # Draw icon & text
        font_title = cls._get_fonts(size=28)
        font_body = cls._get_fonts(size=24)
        
        icon_text = "💬" if icon_type == "whatsapp" else "🚨"
        
        draw.text((box_x + 30, box_y + 20), f"{icon_text}  {title}", fill=(200, 210, 230, 255), font=font_title)
        draw.text((box_x + 30, box_y + 65), body, fill=(255, 255, 255, 255), font=font_body)

    @classmethod
    def draw_phone_mockup(cls, draw, cx, cy, width, height, progress=1.0):
        """Draws smartphone mockup sliding up from bottom."""
        y_offset = int(300 * (1.0 - min(progress * 1.5, 1.0)))
        actual_cy = cy + y_offset
        
        x1 = cx - width // 2
        y1 = actual_cy - height // 2
        x2 = cx + width // 2
        y2 = actual_cy + height // 2
        
        # Bezel
        draw.rounded_rectangle(
            [x1, y1, x2, y2],
            radius=40,
            fill=(10, 12, 20, 255),
            outline=(100, 110, 130, 255),
            width=8
        )
        
        # Screen
        draw.rounded_rectangle(
            [x1 + 10, y1 + 10, x2 - 10, y2 - 10],
            radius=32,
            fill=(15, 18, 30, 255)
        )
        
        # Notch
        notch_w = 120
        notch_h = 24
        draw.rounded_rectangle(
            [cx - notch_w // 2, y1 + 10, cx + notch_w // 2, y1 + notch_h + 10],
            radius=8,
            fill=(10, 12, 20, 255)
        )
        return x1 + 10, y1 + 10, x2 - 10, y2 - 10

    @classmethod
    def draw_revenue_counter(cls, draw, x, y, width, height, max_val=50000, progress=1.0):
        """Draws counts-up revenue lost widget."""
        curr_val = int(max_val * min(progress * 2.0, 1.0))
        
        draw.rounded_rectangle(
            [x, y, x + width, y + height],
            radius=20,
            fill=(25, 15, 20, 230),
            outline=(255, 50, 50, 60),
            width=2
        )
        
        font_lbl = cls._get_fonts(size=24)
        font_num = cls._get_fonts(size=56)
        
        draw.text((x + 30, y + 20), "LOST SALES PIPELINE", fill=(255, 100, 100, 255), font=font_lbl)
        draw.text((x + 30, y + 60), f"₹{curr_val:,}", fill=(255, 50, 50, 255), font=font_num)

    @classmethod
    def draw_dashboard_card(cls, draw, x, y, width, height, title, value, label, trend="down", progress=1.0):
        """Draws dashboard analytics widget."""
        draw.rounded_rectangle(
            [x, y, x + width, y + height],
            radius=20,
            fill=(18, 22, 38, 230),
            outline=(0, 240, 255, 40),
            width=2
        )
        
        font_title = cls._get_fonts(size=24)
        font_value = cls._get_fonts(size=52)
        font_label = cls._get_fonts(size=22)
        
        draw.text((x + 25, y + 20), title, fill=(200, 220, 240, 255), font=font_title)
        draw.text((x + 25, y + 60), value, fill=(255, 255, 255, 255), font=font_value)
        
        trend_color = (255, 50, 50, 255) if trend == "down" else (0, 255, 128, 255)
        trend_symbol = "▼" if trend == "down" else "▲"
        draw.text((x + 25, y + 125), f"{trend_symbol} {label}", fill=trend_color, font=font_label)

    @classmethod
    def render_reel_frame_dynamic(cls, frame_index: int, total_frames: int, main_text: str, slide_type: str, slide_index: int, total_slides: int) -> Image.Image:
        """Renders dynamic, high-end agency ad frame."""
        width, height = 1080, 1920
        t = frame_index / 24.0
        duration = total_frames / 24.0
        progress = t / duration if duration > 0 else 1.0
        
        image = Image.new("RGBA", (width, height), (6, 8, 18, 255))
        draw = ImageDraw.Draw(image)
        
        # Grid lines pattern interrupt animation
        grid_spacing = 160
        grid_offset = int((frame_index % 160) * 0.5)
        for x in range(grid_offset, width, grid_spacing):
            draw.line([(x, 0), (x, height)], fill=(0, 240, 255, 6), width=1)
        for y in range(grid_offset, height, grid_spacing):
            draw.line([(0, y), (width, y)], fill=(240, 0, 255, 6), width=1)
            
        # Left neon bar
        accent_color = (0, 240, 255, 255)
        if slide_type in ("pain_point", "pain"):
            accent_color = (255, 50, 50, 255)
        elif slide_type in ("consequence", "cost"):
            accent_color = (255, 100, 50, 255)
        elif slide_type == "solution":
            accent_color = (0, 255, 128, 255)
        elif slide_type in ("proof", "result"):
            accent_color = (180, 100, 255, 255)
        elif slide_type == "cta":
            accent_color = (240, 0, 255, 255)
            
        draw.rectangle([0, 0, 15, height], fill=accent_color)
        
        font_brand = cls._get_fonts(size=40)
        font_meta = cls._get_fonts(size=30)
        font_main = cls._get_fonts(size=82)
        
        # Header Watermark
        draw.text((80, 120), "DOMAIN EXPANDERS", fill=(255, 255, 255, 255), font=font_brand)
        draw.text((80, 175), "B2B GROWTH ENGINE", fill=accent_color, font=font_meta)
        draw.text((width - 160, 120), f"{slide_index}/{total_slides}", fill=(200, 210, 230, 150), font=font_meta)
        
        if slide_type == "hook":
            banner_y = int(240 + 40 * min(progress * 2.0, 1.0))
            cls.draw_notification_box(
                draw, 
                x=80, 
                y=banner_y, 
                width=920, 
                height=130, 
                title="Lead Routing System", 
                body="⚠️ One lead lost due to slow response (3 hrs ago)", 
                icon_type="alert", 
                progress=progress
            )
            cls.draw_kinetic_text(draw, main_text, t, duration, start_x=80, start_y=750, font=font_main, accent_color=accent_color)
            
        elif slide_type in ("pain_point", "pain"):
            cls.draw_kinetic_text(draw, main_text, t, duration, start_x=80, start_y=400, font=font_main, accent_color=accent_color)
            widget_y = 1100
            cls.draw_dashboard_card(
                draw,
                x=80,
                y=widget_y,
                width=440,
                height=180,
                title="Conversion Rate",
                value="1.4%",
                label="Down 84% this month",
                trend="down",
                progress=progress
            )
            cls.draw_dashboard_card(
                draw,
                x=560,
                y=widget_y,
                width=440,
                height=180,
                title="Unread Leads",
                value="18 leads",
                label="Leaking cash daily",
                trend="down",
                progress=progress
            )
            
        elif slide_type in ("consequence", "cost"):
            cls.draw_kinetic_text(draw, main_text, t, duration, start_x=80, start_y=400, font=font_main, accent_color=accent_color)
            
            # Read lost amount dynamically if available in script text, otherwise ₹50,000
            amt = 50000
            for part in main_text.replace("₹", "").replace(",", "").split():
                if part.isdigit():
                    amt = int(part)
                    break
            cls.draw_revenue_counter(
                draw,
                x=80,
                y=1100,
                width=920,
                height=180,
                max_val=amt,
                progress=progress
            )
            
        elif slide_type == "solution":
            cls.draw_kinetic_text(draw, main_text, t, duration, start_x=80, start_y=400, font=font_main, accent_color=accent_color)
            
            phone_w, phone_h = 560, 680
            px, py, px2, py2 = cls.draw_phone_mockup(draw, cx=540, cy=1400, width=phone_w, height=phone_h, progress=progress)
            
            if progress > 0.2:
                draw.rounded_rectangle(
                    [px + 30, py + 100, px + 350, py + 200],
                    radius=16,
                    fill=(32, 44, 54, 255),
                    outline=(255, 255, 255, 10),
                    width=1
                )
                font_chat = cls._get_fonts(size=20)
                draw.text((px + 50, py + 120), "Client: Send pricing details.", fill=(255, 255, 255, 255), font=font_chat)
                
            if progress > 0.6:
                draw.rounded_rectangle(
                    [px + 120, py + 230, px2 - 30, py + 330],
                    radius=16,
                    fill=(5, 97, 98, 255)
                )
                font_chat = cls._get_fonts(size=20)
                draw.text((px + 140, py + 250), "AI: Done! Book call here: db.ly", fill=(255, 255, 255, 255), font=font_chat)
                
        elif slide_type in ("proof", "result"):
            cls.draw_kinetic_text(draw, main_text, t, duration, start_x=80, start_y=400, font=font_main, accent_color=accent_color)
            
            card_w = 920
            card_h = 100
            for i in range(3):
                offset_y = 1100 + i * 130
                # Scale box confirmation confirmed
                box_progress = min(max((progress - i * 0.2) * 2.0, 0.0), 1.0)
                if box_progress > 0:
                    draw.rounded_rectangle(
                        [80, offset_y, 80 + card_w, offset_y + card_h],
                        radius=16,
                        fill=(18, 28, 42, int(220 * box_progress)),
                        outline=(0, 255, 128, int(60 * box_progress)),
                        width=2
                    )
                    font_cal = cls._get_fonts(size=24)
                    time_str = ["10:00 AM", "11:30 AM", "02:00 PM"][i]
                    draw.text((120, offset_y + 35), f"📅 Appointment Confirmed • {time_str}", fill=(255, 255, 255, 255), font=font_cal)
                    
                    draw.rounded_rectangle(
                        [80 + card_w - 180, offset_y + 25, 80 + card_w - 30, offset_y + 75],
                        radius=8,
                        fill=(0, 120, 60, int(255 * box_progress))
                    )
                    draw.text((80 + card_w - 150, offset_y + 35), "BOOKED", fill=(0, 255, 128, 255), font=font_cal)
                    
        else: # cta
            cls.draw_kinetic_text(draw, main_text, t, duration, start_x=80, start_y=400, font=font_main, accent_color=accent_color)
            
            phone_w, phone_h = 560, 680
            px, py, px2, py2 = cls.draw_phone_mockup(draw, cx=540, cy=1400, width=phone_w, height=phone_h, progress=progress)
            
            # Determine correct keyword to draw based on main_text, defaults to SYSTEM
            word_to_type = "SYSTEM"
            for w in ["LEAK", "FAST", "SYSTEM"]:
                if w in main_text.upper():
                    word_to_type = w
                    break
                    
            visible_chars = int(progress * 1.5 * len(word_to_type))
            visible_chars = min(visible_chars, len(word_to_type))
            typed_str = word_to_type[:visible_chars]
            
            draw.rounded_rectangle(
                [px + 30, py + 480, px2 - 30, py + 560],
                radius=40,
                fill=(30, 35, 50, 255),
                outline=(240, 0, 255, 50),
                width=2
            )
            
            font_dm = cls._get_fonts(size=24)
            draw.text((px + 60, py + 505), typed_str, fill=(240, 0, 255, 255), font=font_dm)
            
            if (frame_index // 6) % 2 == 0 and visible_chars < len(word_to_type):
                cursor_x = px + 60 + draw.textlength(typed_str, font=font_dm)
                draw.line([(cursor_x + 2, py + 500), (cursor_x + 2, py + 535)], fill=(240, 0, 255, 255), width=3)
                
            draw.text((px2 - 130, py + 505), "Send", fill=(0, 240, 255, 255), font=font_dm)
            
        return image

    @classmethod
    def generate_reel(cls, reel_data: Dict[str, Any], output_folder: str = "output/reels") -> str:
        """Stitches dynamic animated frames together, synchronizes with Piper TTS voiceover, and adds background music."""
        os.makedirs(output_folder, exist_ok=True)
        
        topic = reel_data.get("topic_title", "AI Automation")
        sections = reel_data.get("sections", [])
        
        total_slides = len(sections)
        temp_folders = []
        clips = []
        audio_clips = []
        
        try:
            for idx, sec in enumerate(sections):
                frame_idx = idx + 1
                main_text = sec.get("script", "Direct message content.")
                slide_type = sec.get("type", "normal")
                
                # Generate TTS voiceover wav
                wav_filename = f"temp_voiceover_{frame_idx:02d}.wav"
                wav_path = os.path.join(output_folder, wav_filename)
                AudioEngine.generate_voiceover(main_text, wav_path)
                
                # Load TTS as audio clip to determine duration
                audio_clip = AudioFileClip(wav_path)
                duration = max(audio_clip.duration, 2.2) # minimum 2.2 seconds to read frame text
                audio_clips.append(audio_clip)
                
                # Render animation sequence of PNG frames
                fps = 24
                total_frames = int(duration * fps)
                sec_temp_paths = []
                
                for f in range(total_frames):
                    img = cls.render_reel_frame_dynamic(
                        frame_index=f,
                        total_frames=total_frames,
                        main_text=main_text,
                        slide_type=slide_type,
                        slide_index=frame_idx,
                        total_slides=total_slides
                    )
                    temp_filename = f"temp_frame_sec_{frame_idx:02d}_{f:04d}.png"
                    temp_path = os.path.join(output_folder, temp_filename)
                    img.save(temp_path, "PNG")
                    sec_temp_paths.append(temp_path)
                
                temp_folders.append(sec_temp_paths)
                
                # Create MoviePy clip from frame sequence
                clip = ImageSequenceClip(sec_temp_paths, fps=fps)
                
                # Synchronize audio
                clip = clip.with_audio(audio_clip)
                clips.append(clip)
            
            # Concatenate video clips
            final_video_clip = concatenate_videoclips(clips, method="compose")
            total_duration = final_video_clip.duration
            voiceover_audio = final_video_clip.audio
            
            # Load background music & mix
            if os.path.exists(BG_MUSIC_PATH):
                try:
                    bg_music = AudioFileClip(BG_MUSIC_PATH).subclipped(0, total_duration).with_volume_scaled(0.12)
                    final_audio = CompositeAudioClip([voiceover_audio, bg_music])
                except Exception as e:
                    logger.error(f"Error mixing background music: {e}")
                    final_audio = voiceover_audio
            else:
                final_audio = voiceover_audio
            
            final_video_clip = final_video_clip.with_audio(final_audio)
            
            clean_topic = "".join(c for c in topic if c.isalnum() or c in (" ", "_")).rstrip()
            clean_topic = clean_topic.replace(" ", "_").lower()[:30]
            video_filename = f"reel_{clean_topic}.mp4"
            final_video_path = os.path.join(output_folder, video_filename)
            
            logger.info(f"Writing compiled ad-style Reel video: {final_video_path}")
            final_video_clip.write_videofile(
                final_video_path,
                fps=24,
                codec="libx264",
                audio_codec="aac",
                logger=None
            )
            
            # Close active audio clips to release handles
            for aud in audio_clips:
                aud.close()
            if 'bg_music' in locals():
                bg_music.close()
                
            logger.info(f"Reel video generated successfully: {final_video_path}")
            return final_video_path
            
        finally:
            # Cleanup temp visual files
            for sec_paths in temp_folders:
                for t_path in sec_paths:
                    try:
                        if os.path.exists(t_path):
                            os.remove(t_path)
                    except Exception as e:
                        logger.warning(f"Failed to clean up temporary frame {t_path}: {e}")
            
            # Clean up temp audios
            for idx in range(len(sections)):
                wav_path = os.path.join(output_folder, f"temp_voiceover_{idx+1:02d}.wav")
                try:
                    if os.path.exists(wav_path):
                        os.remove(wav_path)
                except Exception as e:
                    logger.warning(f"Failed to clean up temporary audio {wav_path}: {e}")
