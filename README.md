# Jimaku Scraper

**CLI scraper for [Jimaku.cc](https://jimaku.cc)**

*Fast concurrent downloads • Continue from where you left • Rescan the site and update your collection* 

![Screenshot](Screenshot.png?raw=true)

---

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager) (if not installing deps via pacman)

### Quick Start

```bash
# Clone the repository
git clone https://github.com/chicorykvass/jimaku-scraper.git
cd jimaku-scraper

# Install dependencies
pip install -r requirements.txt

# OR install them with pacman on Arch-based distros
sudo pacman -Syu python-requests python-beautifulsoup4 python-tqdm
```

---

## Usage

```bash
python scraper.py
```

---

## Dependencies

- **[Requests](https://requests.readthedocs.io/)** - HTTP library
- **[Beautiful Soup](https://beautiful-soup-4.readthedocs.io/)** - HTML and XML parsing
- **[tqdm](https://tqdm.github.io/)** - Progress bars

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.