# audio_module.py - الأصوات

import os
import threading
import numpy as np

class AudioModule:
    def __init__(self):
        self.enabled = True
        self._init_audio()
    
    def _init_audio(self):
        try:
            import pygame
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.pygame = pygame
            self._generate_sounds()
            self.available = True
        except Exception as e:
            print(f"⚠️ الصوت غير متاح: {e}")
            self.available = False
    
    def _generate_sounds(self):
        """توليد أصوات برمجياً"""
        sample_rate = 44100
        
        # صوت القبول (نغمة صاعدة)
        self.success_sound = self._generate_tone(
            [440, 550, 660], 0.15, sample_rate
        )
        
        # صوت الرفض (نغمة هابطة)
        self.denied_sound = self._generate_tone(
            [300, 250, 200], 0.2, sample_rate
        )
        
        # صوت الطوارئ (نغمة متكررة)
        self.panic_sound = self._generate_tone(
            [800, 800, 800], 0.1, sample_rate, beep=True
        )
        
        # صوت التحذير
        self.warning_sound = self._generate_tone(
            [400, 400], 0.15, sample_rate
        )
    
    def _generate_tone(self, frequencies, duration, 
                        sample_rate=44100, beep=False):
        """توليد نغمة"""
        try:
            samples = []
            for freq in frequencies:
                t = np.linspace(0, duration, 
                               int(sample_rate * duration), False)
                tone = np.sin(2 * np.pi * freq * t)
                
                # Fade in/out
                fade_samples = int(sample_rate * 0.01)
                if len(tone) > fade_samples * 2:
                    fade_in = np.linspace(0, 1, fade_samples)
                    fade_out = np.linspace(1, 0, fade_samples)
                    tone[:fade_samples] *= fade_in
                    tone[-fade_samples:] *= fade_out
                
                samples.append(tone)
            
            combined = np.concatenate(samples)
            combined = (combined * 32767).astype(np.int16)
            stereo = np.column_stack([combined, combined])
            
            sound = self.pygame.sndarray.make_sound(stereo)
            return sound
        except Exception as e:
            print(f"خطأ في توليد الصوت: {e}")
            return None
    
    def play_success(self):
        self._play(self.success_sound)
    
    def play_denied(self):
        self._play(self.denied_sound)
    
    def play_panic(self):
        self._play(self.panic_sound)
    
    def play_warning(self):
        self._play(self.warning_sound)
    
    def _play(self, sound):
        if self.enabled and self.available and sound:
            try:
                threading.Thread(
                    target=sound.play, daemon=True
                ).start()
            except:
                pass
    
    def toggle(self):
        self.enabled = not self.enabled
        return self.enabled