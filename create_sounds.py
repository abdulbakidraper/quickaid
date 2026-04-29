"""Create MP3 sound files for QuickAid emergency alerts"""
import os
import wave
import struct
import math

# Create sounds directory
sounds_dir = os.path.join(os.path.dirname(__file__), 'static', 'sounds')
os.makedirs(sounds_dir, exist_ok=True)
print(f"[SOUNDS] Created directory: {sounds_dir}")

def create_beep_wav(filename, frequency=1000, duration=0.5, volume=0.5):
    """Create a WAV beep sound"""
    filepath = os.path.join(sounds_dir, filename)
    
    # Audio parameters
    sample_rate = 44100
    num_samples = int(duration * sample_rate)
    
    # Create WAV file
    with wave.open(filepath, 'w') as wav:
        wav.setnchannels(1)  # Mono
        wav.setsampwidth(2)  # 2 bytes per sample
        wav.setframerate(sample_rate)
        
        # Generate sine wave
        for i in range(num_samples):
            t = i / sample_rate
            # Add some decay for better sound
            decay = 1.0 - (i / num_samples) * 0.3
            value = int(volume * 32767 * decay * math.sin(2 * math.pi * frequency * t))
            wav.writeframes(struct.pack('h', value))
    
    print(f"[SOUNDS] Created: {filename}")

def create_alarm_wav(filename, duration=2.0):
    """Create an alarm sound with alternating beeps"""
    filepath = os.path.join(sounds_dir, filename)
    
    sample_rate = 44100
    num_samples = int(duration * sample_rate)
    
    with wave.open(filepath, 'w') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        
        for i in range(num_samples):
            t = i / sample_rate
            # Alternating high-low beep pattern
            beep_pattern = 1 if (t % 0.2) < 0.1 else 0
            freq = 1200 if beep_pattern else 800
            value = int(0.8 * 32767 * beep_pattern * math.sin(2 * math.pi * freq * t))
            wav.writeframes(struct.pack('h', value))
    
    print(f"[SOUNDS] Created: {filename}")

# Create emergency alert sounds
print("\n[SOUNDS] Generating emergency alert sounds...")
print("=" * 50)

# Standard emergency beep
create_beep_wav('emergency_alert.wav', frequency=1000, duration=1.0)

# High-priority alarm
create_alarm_wav('alarm.wav', duration=2.0)

# Notification sound (gentler)
create_beep_wav('notification.wav', frequency=600, duration=0.3)

# Success sound
create_beep_wav('success.wav', frequency=800, duration=0.2)

# Error sound
create_beep_wav('error.wav', frequency=300, duration=0.5)

print("=" * 50)
print(f"[SOUNDS] All sound files created in: {sounds_dir}")
print("\nFiles created:")
for f in os.listdir(sounds_dir):
    print(f"  - {f}")
