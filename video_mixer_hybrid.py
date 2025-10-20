import os
import random
import cv2
import numpy as np
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_audioclips, VideoClip
from datetime import datetime
import tempfile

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

def get_video_info(video_path):
    """Get video duration and properties using OpenCV"""
    try:
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = frame_count / fps if fps > 0 else 0
        cap.release()
        
        return {
            'duration': duration,
            'fps': fps,
            'width': width,
            'height': height,
            'frame_count': frame_count
        }
    except Exception as e:
        print(f"Error getting info for {video_path}: {e}")
        return None

def extract_audio(video_path):
    """Extract audio from video using MoviePy"""
    try:
        video = VideoFileClip(video_path)
        if video.audio is not None:
            audio = video.audio
            return audio
        else:
            return None
    except Exception as e:
        print(f"  Warning: Could not extract audio from {os.path.basename(video_path)}: {e}")
        return None

def create_mixed_video_hybrid(target_duration=120, videos_folder="Videos", output_name=None):
    """
    Create a mixed video using OpenCV for video and MoviePy for audio (BEST OF BOTH WORLDS)
    
    Args:
        target_duration: Target video length in seconds (default 120 = 2 minutes)
        videos_folder: Folder containing source videos
        output_name: Name of output file (auto-generated if None)
    """
    print("=" * 60)
    print("HYBRID VIDEO MIXER BOT - Creating 2 Minute Mixed Video")
    print("OpenCV (Video) + MoviePy (Audio) = Best of Both! 🚀")
    print("=" * 60)
    
    # Get all videos
    video_files = get_all_videos(videos_folder)
    
    if not video_files:
        print("No videos found! Exiting...")
        return
    
    # Generate output filename
    if output_name is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_name = f"mixed_video_{timestamp}.mp4"
    
    print(f"\nTarget duration: {target_duration} seconds ({target_duration/60:.1f} minutes)")
    print(f"Using full video clips (randomly shuffled)")
    print(f"Output file: {output_name}\n")
    
    # Get info for all videos
    print("Analyzing videos...")
    video_info = []
    for video in video_files:
        info = get_video_info(video)
        if info and info['duration'] > 0:
            video_info.append({'path': video, **info})
            print(f"  {os.path.basename(video)}: {info['duration']:.1f}s ({info['width']}x{info['height']} @ {info['fps']:.1f}fps)")
    
    if not video_info:
        print("No valid videos found!")
        return
    
    # Use the most common resolution and fps
    widths = [v['width'] for v in video_info]
    heights = [v['height'] for v in video_info]
    fps_values = [v['fps'] for v in video_info]
    
    target_width = max(set(widths), key=widths.count)
    target_height = max(set(heights), key=heights.count)
    target_fps = max(set(fps_values), key=fps_values.count)
    
    print(f"\nOutput resolution: {target_width}x{target_height} @ {target_fps:.1f}fps")
    
    # Shuffle and select videos until we reach target duration
    selected_videos = []
    current_duration = 0
    shuffled_videos = video_info.copy()
    random.shuffle(shuffled_videos)
    
    print("\nSelecting videos...")
    print("-" * 60)
    
    video_index = 0
    clip_number = 1
    while current_duration < target_duration:
        # Get next video (cycle through if we run out)
        video = shuffled_videos[video_index % len(shuffled_videos)]
        
        selected_videos.append(video)
        current_duration += video['duration']
        
        print(f"Clip {clip_number}: {os.path.basename(video['path'])} "
              f"({video['duration']:.1f}s) - Total: {current_duration:.1f}s")
        
        clip_number += 1
        video_index += 1
        
        # Re-shuffle if we've used all videos and need more
        if video_index % len(shuffled_videos) == 0:
            random.shuffle(shuffled_videos)
    
    print("-" * 60)
    print(f"\nTotal clips: {len(selected_videos)}")
    print(f"Total duration: {current_duration:.1f} seconds ({current_duration/60:.1f} minutes)")
    
    # Create temporary video file (without audio)
    temp_video = tempfile.NamedTemporaryFile(delete=False, suffix='_temp.mp4').name
    
    # Step 1: Create video using OpenCV (fast!)
    print("\n🎬 Step 1/2: Creating video with OpenCV (fast)...")
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(temp_video, fourcc, target_fps, (target_width, target_height))
    
    if not out.isOpened():
        print("Error: Could not create output video file!")
        return
    
    # Process each selected video
    total_frames = 0
    for i, video in enumerate(selected_videos):
        print(f"  Processing clip {i+1}/{len(selected_videos)}: {os.path.basename(video['path'])}")
        
        cap = cv2.VideoCapture(video['path'])
        
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Resize frame if needed
            if frame.shape[1] != target_width or frame.shape[0] != target_height:
                frame = cv2.resize(frame, (target_width, target_height))
            
            out.write(frame)
            frame_count += 1
            total_frames += 1
            
            if frame_count % 100 == 0:
                print(f"    Frames: {frame_count}...", end='\r')
        
        print(f"    Frames: {frame_count} - Done!     ")
        cap.release()
    
    out.release()
    print(f"  ✓ Video created: {total_frames} total frames")
    
    # Step 2: Extract and combine audio using MoviePy
    print("\n🎵 Step 2/2: Processing audio with MoviePy...")
    
    audio_clips = []
    for i, video in enumerate(selected_videos):
        print(f"  Extracting audio {i+1}/{len(selected_videos)}: {os.path.basename(video['path'])}")
        audio = extract_audio(video['path'])
        if audio is not None:
            audio_clips.append(audio)
    
    # Combine audio and video
    if audio_clips:
        print("\n🔊 Combining audio tracks...")
        combined_audio = concatenate_audioclips(audio_clips)
        
        print("🎬 Merging video and audio...")
        temp_video_clip = VideoFileClip(temp_video)
        final_video = temp_video_clip.set_audio(combined_audio)
        
        print(f"\n💾 Writing final video to '{output_name}'...")
        final_video.write_videofile(
            output_name,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            fps=target_fps,
            preset='medium'
        )
        
        # Clean up
        final_video.close()
        temp_video_clip.close()
        combined_audio.close()
        for audio in audio_clips:
            audio.close()
    else:
        print("\n⚠️ No audio found in source videos, saving video only...")
        # Just rename temp video to output
        import shutil
        shutil.move(temp_video, output_name)
    
    # Remove temporary file
    try:
        if os.path.exists(temp_video):
            os.remove(temp_video)
    except:
        pass
    
    print("\n" + "=" * 60)
    print("✓ Video created successfully!")
    print(f"✓ Output file: {output_name}")
    print(f"✓ Total frames processed: {total_frames}")
    print(f"✓ Final duration: ~{current_duration:.1f} seconds ({current_duration/60:.1f} minutes)")
    print(f"✓ Audio tracks combined: {len(audio_clips)}")
    print("=" * 60)

if __name__ == "__main__":
    # You can customize these parameters:
    # - target_duration: Target length in seconds (120 = 2 minutes)
    # - videos_folder: Folder containing source videos
    # - output_name: Custom output filename (or None for auto-generated)
    
    create_mixed_video_hybrid(
        target_duration=120,      # 2 minutes = 120 seconds
        videos_folder="Videos",   # Source folder
        output_name=None          # Auto-generate filename
    )

