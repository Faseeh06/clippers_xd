import os
import random
from moviepy.editor import VideoFileClip, concatenate_videoclips
from datetime import datetime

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

def get_full_video(video_path):
    """
    Load the full video clip
    """
    try:
        video = VideoFileClip(video_path)
        return video
    except Exception as e:
        print(f"Error processing {video_path}: {e}")
        return None

def create_mixed_video_moviepy(target_duration=420, videos_folder="Videos", output_name=None):
    """
    Create a mixed video from random full clips using MoviePy
    
    Args:
        target_duration: Target video length in seconds (default 420 = 7 minutes)
        videos_folder: Folder containing source videos
        output_name: Name of output file (auto-generated if None)
    """
    print("=" * 60)
    print("MOVIEPY VIDEO MIXER BOT - Creating 7 Minute Mixed Video")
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
    
    clips = []
    current_duration = 0
    clip_number = 1
    
    print("Collecting full video clips...")
    print("-" * 60)
    
    # Shuffle the video files for random order
    shuffled_videos = video_files.copy()
    random.shuffle(shuffled_videos)
    
    # Keep adding full videos until we reach target duration
    video_index = 0
    while current_duration < target_duration:
        # Get next video (cycle through if we run out)
        random_video = shuffled_videos[video_index % len(shuffled_videos)]
        
        # Get the full video
        clip = get_full_video(random_video)
        
        if clip is not None:
            clips.append(clip)
            current_duration += clip.duration
            print(f"Clip {clip_number}: {os.path.basename(random_video)} "
                  f"({clip.duration:.1f}s) - Total: {current_duration:.1f}s")
            clip_number += 1
            video_index += 1
            
            # Re-shuffle if we've used all videos and need more
            if video_index % len(shuffled_videos) == 0:
                random.shuffle(shuffled_videos)
        else:
            print(f"Failed to process clip from {os.path.basename(random_video)}")
            video_index += 1
    
    print("-" * 60)
    print(f"\nTotal clips collected: {len(clips)}")
    print(f"Total duration: {current_duration:.1f} seconds ({current_duration/60:.1f} minutes)")
    
    # Concatenate all clips
    print("\nConcatenating clips...")
    final_video = concatenate_videoclips(clips, method="compose")
    
    # Write the final video
    print(f"\nRendering video to '{output_name}'...")
    print("This may take a while, please wait...")
    
    final_video.write_videofile(
        output_name,
        codec='libx264',
        audio_codec='aac',
        temp_audiofile='temp-audio.m4a',
        remove_temp=True,
        fps=30,
        threads=4,
        preset='medium'
    )
    
    # Clean up
    final_video.close()
    for clip in clips:
        clip.close()
    
    print("\n" + "=" * 60)
    print("✓ Video created successfully!")
    print(f"✓ Output file: {output_name}")
    print(f"✓ Final duration: {final_video.duration:.1f} seconds ({final_video.duration/60:.1f} minutes)")
    print("=" * 60)

if __name__ == "__main__":
    # You can customize these parameters:
    # - target_duration: Target length in seconds (420 = 7 minutes)
    # - videos_folder: Folder containing source videos
    # - output_name: Custom output filename (or None for auto-generated)
    
    create_mixed_video_moviepy(
        target_duration=420,      # 7 minutes = 420 seconds
        videos_folder="Videos",   # Source folder
        output_name=None          # Auto-generate filename
    )

