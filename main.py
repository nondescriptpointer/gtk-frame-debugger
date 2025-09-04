#!/usr/bin/env python3
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
gi.require_version('GLib', '2.0')

from gi.repository import Gtk, Gdk, GLib, GObject
import time
import math
import threading
import argparse
from datetime import datetime

class InputLagDebugger(Gtk.ApplicationWindow):
    def __init__(self, start_animation=True, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.set_title("Input Lag Debugger")
        self.set_default_size(800, 600)
        self.set_resizable(True)
        
        # Animation state
        self.animation_id = None
        self.frame_count = 0
        self.last_fps_time = time.time()
        self.fps = 0.0
        
        # Setup UI
        self.setup_ui()
        
        # Start animation if requested
        if start_animation:
            self.start_animation()
        
        # Connect signals
        self.connect('close-request', self.on_close_request)
    
    def setup_ui(self):
        # Main container
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        main_box.set_margin_start(20)
        main_box.set_margin_end(20)
        main_box.set_margin_top(20)
        main_box.set_margin_bottom(20)
        
        # Title
        title_label = Gtk.Label()
        title_label.set_markup("<span size='x-large' weight='bold'>Input Lag Debugger</span>")
        title_label.set_halign(Gtk.Align.CENTER)
        main_box.append(title_label)
        
        # FPS display
        self.fps_label = Gtk.Label()
        self.fps_label.set_markup("<span size='large'>FPS: 0.0</span>")
        self.fps_label.set_halign(Gtk.Align.CENTER)
        main_box.append(self.fps_label)
        
        # Animation area
        self.animation_area = Gtk.DrawingArea()
        self.animation_area.set_draw_func(self.on_draw, None)
        self.animation_area.set_size_request(400, 300)
        self.animation_area.set_halign(Gtk.Align.CENTER)
        main_box.append(self.animation_area)
        
        # Click button
        self.click_button = Gtk.Button(label="Click Me!")
        self.click_button.set_size_request(200, 50)
        self.click_button.set_halign(Gtk.Align.CENTER)
        self.click_button.connect('clicked', self.on_button_clicked)
        main_box.append(self.click_button)
        
        # Timestamp log
        timestamp_frame = Gtk.Frame(label="Click Timestamps")
        timestamp_frame.set_margin_top(20)
        
        timestamp_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        timestamp_frame.set_child(timestamp_box)
        
        # Timestamp list
        self.timestamp_list = Gtk.ListBox()
        self.timestamp_list.set_size_request(400, 200)
        timestamp_box.append(self.timestamp_list)
        
        # Clear button
        clear_button = Gtk.Button(label="Clear Log")
        clear_button.connect('clicked', self.on_clear_log)
        timestamp_box.append(clear_button)
        
        main_box.append(timestamp_frame)
        
        # Instructions
        instructions = Gtk.Label()
        instructions.set_markup(
            "<span size='small'>"
            "Click the button above to log precise timestamps. "
            "Watch the animation for stutters. "
            "Monitor FPS for performance issues."
            "</span>"
        )
        instructions.set_halign(Gtk.Align.CENTER)
        instructions.set_wrap(True)
        main_box.append(instructions)
        
        self.set_child(main_box)
    
    def on_button_clicked(self, button):
        # Get high-precision timestamp
        timestamp = time.time()
        timestamp_ns = time.time_ns()
        
        # Format timestamp
        dt = datetime.fromtimestamp(timestamp)
        formatted_time = dt.strftime("%H:%M:%S.%f")[:-3]  # Millisecond precision
        
        # Create log entry
        log_text = f"{formatted_time} (ns: {timestamp_ns})"
        
        # Add to list
        row = Gtk.ListBoxRow()
        label = Gtk.Label(label=log_text)
        label.set_halign(Gtk.Align.START)
        label.set_margin_start(10)
        row.set_child(label)
        
        self.timestamp_list.append(row)
        
        # Scroll to bottom
        self.timestamp_list.select_row(row)
        
        # Log to console for debugging
        print(f"CLICK: {log_text}")
        
        # Force redraw to see immediate response
        self.animation_area.queue_draw()
    
    def on_clear_log(self, button):
        # Remove all children from the list
        while self.timestamp_list.get_first_child():
            child = self.timestamp_list.get_first_child()
            self.timestamp_list.remove(child)
    
    def start_animation(self):
        def animate():
            self.frame_count += 1
            
            # Calculate FPS every second
            current_time = time.time()
            if current_time - self.last_fps_time >= 1.0:
                self.fps = self.frame_count / (current_time - self.last_fps_time)
                self.frame_count = 0
                self.last_fps_time = current_time
                
                # Update FPS label
                GLib.idle_add(self.update_fps_label)
            
            # Queue redraw
            self.animation_area.queue_draw()
            
            # Schedule next frame (target 60 FPS)
            self.animation_id = GLib.timeout_add(16, animate)  # ~60 FPS
        
        # Start animation loop
        GLib.idle_add(animate)
    
    def update_fps_label(self):
        self.fps_label.set_markup(f"<span size='large'>FPS: {self.fps:.1f}</span>")
        return False
    
    def on_draw(self, drawing_area, cr, width, height, user_data):
        # Clear background
        cr.set_source_rgb(0.1, 0.1, 0.1)
        cr.paint()
        
        # Get current time for animation
        current_time = time.time()
        
        # Draw animated circle
        center_x = width / 2
        center_y = height / 2
        radius = 50 + 20 * math.sin(current_time * 2)
        
        # Circle color based on time
        hue = (current_time * 30) % 360
        r, g, b = self.hsv_to_rgb(hue, 0.8, 0.9)
        cr.set_source_rgb(r, g, b)
        
        cr.arc(center_x, center_y, radius, 0, 2 * math.pi)
        cr.fill()
        
        # Draw moving dot
        dot_x = center_x + 100 * math.cos(current_time * 3)
        dot_y = center_y + 100 * math.sin(current_time * 3)
        
        cr.set_source_rgb(1.0, 1.0, 1.0)
        cr.arc(dot_x, dot_y, 8, 0, 2 * math.pi)
        cr.fill()
        
        # Draw grid lines for stutter detection
        cr.set_source_rgb(0.3, 0.3, 0.3)
        cr.set_line_width(1)
        
        for i in range(0, width, 20):
            cr.move_to(i, 0)
            cr.line_to(i, height)
            cr.stroke()
        
        for i in range(0, height, 20):
            cr.move_to(0, i)
            cr.line_to(width, i)
            cr.stroke()
        
        # Draw frame counter
        cr.set_source_rgb(1.0, 1.0, 1.0)
        cr.select_font_face("Sans", 0, 0)
        cr.set_font_size(16)
        cr.move_to(10, 30)
        cr.show_text(f"Frame: {self.frame_count}")
    
    def hsv_to_rgb(self, h, s, v):
        """Convert HSV to RGB color values"""
        h = h / 360.0
        i = int(h * 6)
        f = h * 6 - i
        p = v * (1 - s)
        q = v * (1 - f * s)
        t = v * (1 - (1 - f) * s)
        
        if i % 6 == 0:
            return v, t, p
        elif i % 6 == 1:
            return q, v, p
        elif i % 6 == 2:
            return p, v, t
        elif i % 6 == 3:
            return p, q, v
        elif i % 6 == 4:
            return t, p, v
        else:
            return v, p, q
    
    def on_close_request(self, window):
        if self.animation_id:
            GLib.source_remove(self.animation_id)
        self.close()
        return True

class InputLagDebuggerApp(Gtk.Application):
    def __init__(self, start_animation=True):
        super().__init__(application_id="com.stardust.inputlagdebugger")
        self.window = None
        self.start_animation = start_animation
    
    def do_activate(self):
        if not self.window:
            self.window = InputLagDebugger(start_animation=self.start_animation, application=self)
        self.window.present()

def main():
    parser = argparse.ArgumentParser(description='GTK Frame Debugger - A small GTK4 application to debug rendering framerate and input lag.')
    parser.add_argument('--no-animation', action='store_true', 
                       help='Disable animation')
    
    args = parser.parse_args()
    
    # Start animation by default, unless --no-animation is specified
    start_animation = not args.no_animation
    
    app = InputLagDebuggerApp(start_animation=start_animation)
    return app.run(None)

if __name__ == "__main__":
    main() 
