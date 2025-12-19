# Snapchat Memories Downloader

This repository provides Python scripts to download all your Snapchat Memories from your exported data. It preserves original file types (`.jpg`, `.png`, `.mp4`, `.zip`), supports resumable downloads, can restore the original date metadata based on timestamps in the filenames, and can sort the files into folders based by month. 

# 1. Request Your Data

To start, you need to request your data from Snapchat. 

1. On a laptop, open [accounts.snapchat.com](https://accounts.snapchat.com/v2/login).
2. Log in to your Snapchat Account.
3. Navigate to [My Data](https://accounts.snapchat.com/v2/download-my-data). 
4. Select which data to include. If you only want your memories, you can select "Export your Memories" and then click "Request Only Memories". 
5. Select the date range you want to save the memories for. If you want your entire history, make sure to click "All Time". 
6. Confirm the email address where your data will be sent. 
7. Click "submit".

The export will be emailed to you, which may take hours or a few days depending on the size.


# 2. Extract Your Data

After downloading the zip and extracting the files, you’ll find a folder with `memories_history.html`. This page contains download links for your Memories based on the location in AWS where they are stored on Snapchat's servers. 

Instead of using the page manually (which can be quite glitchy), this repo automates the downloads. Sometimes 503 errors occur — run the script multiple times until all files are downloaded.

Downloaded files are named with the following format: 



Do the following to run the downloader:

```bash
python download_snapchat_memories.py --html /path/to/memories_history.html --output /path/to/exported/memories/folder
```

There are 3 types of files that will be saved with the format `YYYY-MM-DD_HH-MM-SS_UTC_Snapchat.<ext>`. :
* `.jpg`: images
* `.mp4`: videos
* `.zip`: memories which include media and a text overlay. 


## 3. Process Zipped Files
Snapchat automatically creates a `.zip` file for any memeory that inludes text overlay, containing the media and the overlay as separate files. 

The `process_zips.sh` Bash script cleans up these files by renaming the media to include the date to match the format of the other files extracted in step 2 and flatten the folder structure by extraxting each zip, moving the files up, and removing the empty directories. 

```bash
chmod +x ./process_zips.sh
./process_zips.sh /path/to/exported/memories/folder
```


## 4. Restore Original Date Metadata

Update photos and videos so their metadata matches the original creation date. Filenames must include timestamps in the format: `YYYY-MM-DD-HH-MM-SS`. In order for this to run, you must have `exiftool` installed, which can be installed with `sudo apt install libimage-exiftool-perl`. 

```bash
python add_date_metadata.py --src_dir /path/to/exported/memories/folder
```



## 5. Sort by Date [optional]
You can organize the files into folders by month, so it's easier to flip through them and you don't have to load everything at once. 

creates folders for each month so it's easier to load through and yeah.

```bash
python sort_by_date.py --src_dir /path/to/exported/memories/folder --dst_dir /new/save/path/
```