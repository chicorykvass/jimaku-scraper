import requests
import os
import shutil
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup

# Request function (4 retries)
def request_with_retries(url):
    for r in range(5):
        try:
            response = requests.get(url, headers=headers)
        except Exception:
            if r < 4:
                pass
            else:
                raise
        else:
            return response

# Downloader function
def download_file(file):
    f_name = file.text
    if not os.path.isfile(os.path.join(save_path, f_name)):
        file_response = request_with_retries(site_url + file.get('href'))
        if file_response.status_code == 200:
            with open(os.path.join(save_path, f_name), 'wb') as file:
                pbar.colour='#53CA8F'
                file.write(file_response.content)
    else:
        pbar.colour='#00FFFF'
    pbar.update(1)

# Show's directory name
def safe_name(name):
    # We don't want slashes
    name = name.replace('/', '╱')
    
    # We don't want it to begin with a period either
    if name[0] == ".":
        name = name.replace('.', '․', 1)

    return name

def print_n_titles():
    print('\nNumber of titles downloaded: \u001b[36m' + f"{num_dirs}" + '\u001b[0m')
    print('Number of titles on Jimaku: \u001b[36m' + f"{len(uniques)}" + '\u001b[0m\n')

# Site URL
site_url = 'https://jimaku.cc'

# User Agent
headers = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36'
}

print('\n\u001b[33;1m1\u001b[0m — \u001b[31mAnime\u001b[0m\n\u001b[33;1m2\u001b[0m — \u001b[34mLive Action\u001b[0m\n')
inp = int(input('Your choice (default=1): ').strip() or "1")

# Subtitle entries list URL
list_url = site_url + '/dramas' if inp == 2 else site_url

# Do we want anime or TV and movies?
genre = 'Live Action' if inp == 2 else 'Anime'

# Make the request
entry_list_response = request_with_retries(list_url)

# Encoding is broken otherwise
entry_list_response.encoding = 'utf-8'

# Parse the HTML using BeautifulSoup
soup = BeautifulSoup(entry_list_response.text, 'html.parser')

# Get the entry links from the page
links = soup.select('a[href*=entry]')

subs_path = 'Japanese Subtitles/' + genre

# We'll make the directories if they don't exist
if not os.path.exists(subs_path):
    os.makedirs(subs_path)

num_dirs = len(next(os.walk(subs_path))[1])
titles = [link.text for link in links]
# Some titles have doubles
uniques = set()
for x in titles:
    if not x in uniques:
        uniques.add(x)
            
if not num_dirs > len(uniques):
    print_n_titles()

if num_dirs:
    # Determine whether the last title is already downloaded
    last_entry_name = safe_name(links[-1].text)

    directories = list()
    dirnames = list()

    uniques = set(map(safe_name, uniques))

    for root, dirs, files in os.walk(subs_path):
        directories += [os.path.join(root,i) for i in dirs]
        dirnames += [i for i in dirs]


    if uniques and num_dirs > len(uniques):
        deleted_dirs = list(set(dirnames) - uniques)

        for deleted_dir in deleted_dirs:
            shutil.rmtree(subs_path + '/' + deleted_dir)
        
        num_dirs = len(next(os.walk(subs_path))[1])
        print_n_titles()

    if not os.path.exists(subs_path + '/' + last_entry_name):
        # If the last title on server is not downloaded yet, we will continue downloading site content from where we left. For that we need to find the most recently modified subs folder
        last_mod_dir = max(directories,key=os.path.getmtime).rsplit('/',1)[1]

        # Let's find position on the list and remove previous positions
        idx = titles.index(last_mod_dir)

        links = links[idx:]

    # Rescan if everything is downloaded
    elif num_dirs == len(uniques):
        rescan = input('You have downloaded everything. Do you want to rescan? (y/N): ').strip() or 'N'
        print()
        if rescan == 'y' or rescan == 'Y':
            rescan_pos = input('Enter the title from where to begin (or just press \'Enter\'): ').strip()

            if rescan_pos in titles:
                idx = titles.index(rescan_pos)

                links = links[idx:]

            print('\nRescanning...')
        else:
            print('Nothing to do.')
            links = []
        print()

# Let's iterate over the list of titles
for link in links:
    entry = site_url + link.get('href')

    entry_response = request_with_retries(entry)

    entry_response.encoding = 'utf-8'

    soup2 = BeautifulSoup(entry_response.text, 'html.parser')

    # File link elements list
    files = soup2.select('a[href*=download]')

    dirname = safe_name(link.text)
    
    save_path = subs_path + '/' + dirname

    if not os.path.exists(save_path):
        os.makedirs(save_path)

    # There will be 5 concurrent downloads. We'll also use progress bars
    with tqdm(total=len(files), bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt}', colour='#53CA8F', ascii="░█", desc=dirname, leave=True) as pbar:
        with ThreadPoolExecutor(max_workers=5) as executor:
            executor.map(download_file, files)

    print()