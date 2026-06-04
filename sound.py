import math
import array
import random
import pygame

class SoundManager:
    """
    Synthesizes and manages audio effects programmatically.
    Generates PCM buffers in memory to avoid external asset dependency.
    Fails gracefully if no audio output device is present.
    """
    def __init__(self):
        self.enabled = True
        self.eat_sound = None
        self.crash_sound = None
        self.golden_spawn_sound = None
        self.click_sound = None
        self.hover_sound = None
        
        try:
            # Initialize mixer if not already done
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1)
            
            self._generate_all_sounds()
        except Exception as e:
            print(f"Failed to initialize audio: {e}")
            self.enabled = False

    def _generate_all_sounds(self):
        sample_rate = 44100
        
        # 1. Eat Sound: Pitch sweep up from 300 to 750 Hz
        self.eat_sound = self._make_sweep_sound(300, 750, 0.1, sample_rate, 0.25)
        
        # 2. Golden Food Spawn: Chord chime (C5, E5, G5) with exponential decay
        self.golden_spawn_sound = self._make_chime_sound([523.25, 659.25, 783.99], 0.4, sample_rate, 0.2)
        
        # 3. Crash Sound: Low-frequency sweep down blended with white noise
        self.crash_sound = self._make_crash_sound(180, 45, 0.6, sample_rate, 0.45)
        
        # 4. Click Sound: Very fast frequency sweep
        self.click_sound = self._make_sweep_sound(600, 1100, 0.05, sample_rate, 0.2)
        
        # 5. Hover Sound: A tiny mid-pitched sine wave blip
        self.hover_sound = self._make_sine_sound(440, 0.03, sample_rate, 0.1)

    def _make_sine_sound(self, freq, duration, sample_rate, volume):
        num_samples = int(duration * sample_rate)
        buf = array.array('h')
        for i in range(num_samples):
            t = i / sample_rate
            # Soft fade out to prevent clicking artifact at the end
            fade = 1.0 - (i / num_samples) if i > num_samples * 0.8 else 1.0
            val = int(32767 * volume * fade * math.sin(2 * math.pi * freq * t))
            buf.append(val)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _make_sweep_sound(self, start_freq, end_freq, duration, sample_rate, volume):
        num_samples = int(duration * sample_rate)
        buf = array.array('h')
        for i in range(num_samples):
            t = i / sample_rate
            frac = i / num_samples
            # Linear frequency sweep phase calculation (integral of frequency function)
            phase = 2 * math.pi * (start_freq * t + 0.5 * (end_freq - start_freq) * (t ** 2) / duration)
            fade = 1.0 - frac
            val = int(32767 * volume * fade * math.sin(phase))
            buf.append(val)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _make_chime_sound(self, freqs, duration, sample_rate, volume):
        num_samples = int(duration * sample_rate)
        buf = array.array('h')
        for i in range(num_samples):
            t = i / sample_rate
            frac = i / num_samples
            # Exponential decay
            fade = math.exp(-3.5 * frac)
            
            # Average multiple sine waves
            sample_val = 0.0
            for f in freqs:
                sample_val += math.sin(2 * math.pi * f * t)
            sample_val /= len(freqs)
            
            val = int(32767 * volume * fade * sample_val)
            buf.append(val)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _make_crash_sound(self, start_freq, end_freq, duration, sample_rate, volume):
        num_samples = int(duration * sample_rate)
        buf = array.array('h')
        for i in range(num_samples):
            t = i / sample_rate
            frac = i / num_samples
            fade = 1.0 - frac
            
            # Low sweep rumble
            phase = 2 * math.pi * (start_freq * t + 0.5 * (end_freq - start_freq) * (t ** 2) / duration)
            rumble = math.sin(phase)
            
            # Noise burst
            noise = random.uniform(-1.0, 1.0)
            noise_fade = math.exp(-7.0 * frac) # Noise decays rapidly
            
            # Combine 35% rumble and 65% noise
            sample_val = 0.35 * rumble + 0.65 * noise * noise_fade
            val = int(32767 * volume * fade * sample_val)
            buf.append(val)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def play(self, sound_name):
        """Plays the specified sound by name if audio is enabled."""
        if not self.enabled:
            return
        
        sound = getattr(self, f"{sound_name}_sound", None)
        if sound:
            try:
                sound.play()
            except Exception as e:
                print(f"Error playing sound {sound_name}: {e}")

    def toggle(self):
        """Toggles sound on/off and returns the new status."""
        self.enabled = not self.enabled
        return self.enabled
