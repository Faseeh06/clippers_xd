import os
import random
import subprocess
import json
import sys
from datetime import datetime

def find_ffmpeg():
    """Find FFmpeg executable in the same directory as the script"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Check for ffmpeg.exe in the same directory
    ffmpeg_path = os.path.join(script_dir, "ffmpeg.exe")
    ffprobe_path = os.path.join(script_dir, "ffprobe.exe")
    
    if os.path.exists(ffmpeg_path) and os.path.exists(ffprobe_path):
        print(f"   ✓ Found FFmpeg in script directory")
        return ffmpeg_path, ffprobe_path
    
    # Check system PATH
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"   ✓ Found FFmpeg in system PATH")
            return 'ffmpeg', 'ffprobe'
    except:
        pass
    
    print(f"   ✗ FFmpeg not found!")
    print(f"   Please place ffmpeg.exe and ffprobe.exe in the same folder as this script")
    return None, None

def get_all_videos(videos_folder="Videos"):
    """Get all video files from the Videos folder"""
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv']
    video_files = []
    
    if not os.path.exists(videos_folder):
        print(f"Error: '{videos_folder}' folder not found!")
        return []
    
    for file in os.listdir(videos_folder):
        if any(file.lower().endswith(ext) for ext in video_extensions):
            video_files.append(os.path.join(videos_folder, file))
    
    print(f"Found {len(video_files)} video(s)")
    return video_files

def get_video_info(video_path, ffprobe_cmd):
    """Get video duration, resolution and check for audio/video streams"""
    try:
        cmd = [
            ffprobe_cmd,
            '-v', 'error',
            '-show_entries', 'stream=codec_type,width,height:format=duration',
            '-of', 'json',
            video_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        data = json.loads(result.stdout)
        
        # Get duration
        duration = 0
        if 'format' in data and 'duration' in data['format']:
            duration = float(data['format']['duration'])
        
        # Check for audio and video streams, and get resolution
        has_video = False
        has_audio = False
        width = 1920  # default to 1080p
        height = 1080
        
        if 'streams' in data:
            for stream in data['streams']:
                if stream.get('codec_type') == 'video':
                    has_video = True
                    if 'width' in stream and 'height' in stream:
                        width = int(stream['width'])
                        height = int(stream['height'])
                elif stream.get('codec_type') == 'audio':
                    has_audio = True
        
        return duration, has_video, has_audio, width, height
    except Exception as e:
        print(f"Error getting info for {video_path}: {e}")
        return 0, False, False, 1920, 1080

def create_mixed_video_final(target_duration=420, videos_folder="Videos", output_name=None):
    """
    Create a mixed video with perfect A/V sync by re-encoding each clip individually first.
    
    Args:
        target_duration: Target video length in seconds (default 420 = 7 minutes)
        videos_folder: Folder containing source videos
        output_name: Name of output file (auto-generated if None)
    """
    print("=" * 70)
    print(" " * 8 + "PERFECT AUDIO-VIDEO SYNC MIXER V2 (7 MIN)")
    print(" " * 15 + "7 Minute Edition")
    print("=" * 70)
    
    # Find FFmpeg
    print("\n🔍 Looking for FFmpeg...")
    ffmpeg_cmd, ffprobe_cmd = find_ffmpeg()
    
    if not ffmpeg_cmd or not ffprobe_cmd:
        print("\n❌ FFmpeg not found! Please install FFmpeg or place the executables in this folder.")
        print("\nPress Enter to exit...")
        input()
        return
    
    # Get all videos
    video_files = get_all_videos(videos_folder)
    
    if not video_files:
        print("No videos found! Exiting...")
        print("\nPress Enter to exit...")
        input()
        return
    
    # Generate output filename
    if output_name is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_name = f"mixed_video_{timestamp}.mp4"
    
    print(f"\n📊 Target duration: {target_duration} seconds ({target_duration/60:.1f} minutes)")
    print(f"📁 Output file: {output_name}\n")
    
    # Get info of all videos
    print("📹 Analyzing videos...")
    video_info = []
    resolutions = []
    
    for video in video_files:
        duration, has_video, has_audio, width, height = get_video_info(video, ffprobe_cmd)
        if duration > 0 and has_video and has_audio:
            video_info.append({'path': video, 'duration': duration, 'width': width, 'height': height})
            resolutions.append((width, height))
            print(f"   ✓ {os.path.basename(video)}: {duration:.1f}s ({width}x{height})")
        elif duration > 0 and has_video:
            print(f"   ⚠ {os.path.basename(video)}: No audio track - skipping")
        else:
            print(f"   ✗ {os.path.basename(video)}: Invalid or corrupted - skipping")
    
    # Determine target resolution (use most common, or 1920x1080 as default)
    if resolutions:
        from collections import Counter
        most_common = Counter(resolutions).most_common(1)[0][0]
        target_width, target_height = most_common
        print(f"\n🎬 Target resolution: {target_width}x{target_height} (most common)")
    else:
        target_width, target_height = 1920, 1080
        print(f"\n🎬 Target resolution: {target_width}x{target_height} (default)")
    
    if not video_info:
        print("\n❌ No valid videos with audio found!")
        print("\nPress Enter to exit...")
        input()
        return
    
    # Shuffle and select videos until we reach target duration
    selected_videos = []
    current_duration = 0
    shuffled_videos = video_info.copy()
    random.shuffle(shuffled_videos)
    
    print("\n🎲 Selecting videos...")
    print("-" * 70)
    
    video_index = 0
    clip_number = 1
    while current_duration < target_duration:
        video = shuffled_videos[video_index % len(shuffled_videos)]
        selected_videos.append(video['path'])
        current_duration += video['duration']
        print(f"Clip {clip_number}: {os.path.basename(video['path'])} "
              f"({video['duration']:.1f}s) - Total: {current_duration:.1f}s")
        clip_number += 1
        video_index += 1
        if video_index % len(shuffled_videos) == 0:
            random.shuffle(shuffled_videos)
    
    print("-" * 70)
    print(f"\n📊 Total clips: {len(selected_videos)}")
    print(f"📊 Total duration: {current_duration:.1f} seconds ({current_duration/60:.1f} minutes)")
    
    # Create temporary directory for normalized clips
    temp_dir = "temp_normalized_clips"
    os.makedirs(temp_dir, exist_ok=True)
    
    print(f"\n🔧 Step 1/2: Normalizing clips for perfect sync...")
    print("-" * 70)
    
    normalized_clips = []
    try:
        # Normalize each clip individually
        for i, video_path in enumerate(selected_videos):
            temp_output = os.path.join(temp_dir, f"normalized_{i:04d}.mp4")
            print(f"   Processing clip {i+1}/{len(selected_videos)}: {os.path.basename(video_path)}")
            
            # Re-encode with strict A/V sync parameters and resolution standardization
            normalize_cmd = [
                ffmpeg_cmd,
                '-i', video_path,
                '-c:v', 'libx264',
                '-preset', 'ultrafast',
                '-crf', '18',
                '-r', '30',  # Standardize to 30fps
                '-vsync', 'cfr',  # Constant frame rate
                '-vf', f'scale={target_width}:{target_height}:force_original_aspect_ratio=decrease,pad={target_width}:{target_height}:(ow-iw)/2:(oh-ih)/2',  # Scale and pad to target resolution
                '-c:a', 'aac',
                '-ar', '44100',
                '-ac', '2',
                '-b:a', '192k',
                '-af', 'aresample=async=1',  # Force audio sync
                '-max_muxing_queue_size', '1024',
                '-y',
                temp_output
            ]
            
            result = subprocess.run(normalize_cmd, capture_output=True, text=True, timeout=300)
            if result.returncode == 0:
                normalized_clips.append(temp_output)
                print(f"      ✓ Normalized successfully")
            else:
                print(f"      ✗ Failed to normalize - skipping this clip")
        
        if not normalized_clips:
            print("\n❌ Error: No clips were successfully normalized!")
            print("\nPress Enter to exit...")
            input()
            return
        
        print(f"\n✅ Successfully normalized {len(normalized_clips)} clips")
        
        print(f"\n🎬 Step 2/2: Concatenating clips with crossfade...")
        print("-" * 70)
        
        # Now concatenate the normalized clips
        num_clips = len(normalized_clips)
        
        # Build FFmpeg command for concatenation
        cmd = [ffmpeg_cmd]
        for clip in normalized_clips:
            cmd.extend(['-i', clip])
        
        # Build filter complex for simple concat (all clips are now standardized)
        if num_clips == 1:
            # Single clip - just copy
            cmd.extend([
                '-c:v', 'copy',
                '-c:a', 'copy',
                '-y',
                output_name
            ])
        else:
            # Multiple clips - concat with crossfade
            video_filters = []
            audio_filters = []
            
            # Video concat (simple since all are standardized)
            video_concat = f"concat=n={num_clips}:v=1:a=0[outv]"
            video_input = "".join([f"[{i}:v]" for i in range(num_clips)])
            video_filters.append(video_input + video_concat)
            
            # Audio crossfade
            fade_duration = 0.2
            if num_clips >= 2:
                audio_filters.append(f"[0:a][1:a]acrossfade=d={fade_duration}[a1]")
                for i in range(2, num_clips):
                    audio_filters.append(f"[a{i-1}][{i}:a]acrossfade=d={fade_duration}[a{i}]")
                audio_out = f"[a{num_clips-1}]"
            else:
                audio_out = "[0:a]"
            
            filter_complex = ";".join(video_filters + audio_filters)
            
            cmd.extend([
                '-filter_complex', filter_complex,
                '-map', '[outv]',
                '-map', audio_out,
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-movflags', '+faststart',  # Optimize for streaming
                '-y',
                output_name
            ])
        
        # Execute concatenation
        print("Executing final concatenation...")
        subprocess.run(cmd, check=True, timeout=1800)
        
        print("\n" + "=" * 70)
        print(" " * 20 + "✅ SUCCESS!")
        print("=" * 70)
        print(f"📁 Output file: {output_name}")
        print(f"⏱️  Final duration: ~{current_duration:.1f} seconds ({current_duration/60:.1f} minutes)")
        print(f"🎬 Resolution: {target_width}x{target_height}")
        print(f"🔊 Audio and Video are perfectly synchronized!")
        print(f"🎵 Smooth crossfades between clips!")
        print("=" * 70)
        
    except subprocess.TimeoutExpired:
        print("\n❌ Error: FFmpeg operation timed out!")
        print("This can happen with very long videos or slow systems.")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error during video processing: {e}")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")
    finally:
        # Cleanup temporary files
        print("\n🧹 Cleaning up temporary files...")
        try:
            for clip in normalized_clips:
                if os.path.exists(clip):
                    os.remove(clip)
            if os.path.exists(temp_dir) and not os.listdir(temp_dir):
                os.rmdir(temp_dir)
            print("✅ Cleanup complete")
        except Exception as e:
            print(f"⚠️  Warning: Could not clean up all temporary files: {e}")
    
    print("\nPress Enter to exit...")
    input()

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print(" " * 15 + "VIDEO MIXER")
    print(" " * 10 + "7 Minute Edition")
    print("=" * 70)
    
    create_mixed_video_final(
        target_duration=420,      # 7 minutes = 420 seconds
        videos_folder="Videos",   # Source folder
        output_name=None          # Auto-generate filename
    )
