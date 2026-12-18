# Rap Battle NLP Analysis

This Python project analyzes the rap-battle transcripts of MANDABALIW and Jonas.
It reports word frequency, vocabulary size, TTR, rhyme density, and four-bar
rhyme schemes.

## Project Files

- `main.py` - Runs the analysis.
- `input_data.py` - Loads the transcript text files.
- `text_analysis.py` - Cleans text and performs the NLP calculations.
- `dashboard.py` - Creates the HTML dashboard.
- `MAGDABALIW.txt` - MANDABALIW transcript.
- `Jonas.txt` - Jonas transcript.
- `rap_analysis.html` - Generated HTML report.

## Requirements

Install Python, then install scikit-learn:

```bash
pip install scikit-learn
```

## How to Run

Open the project folder in a terminal and run:

```bash
python main.py
```

The program:

1. Loads both transcript files.
2. Cleans and tokenizes the text.
3. Removes stop words.
4. Calculates word frequency, TTR, rhyme density, and rhyme schemes.
5. Creates `rap_analysis.html`.
6. Opens the HTML report in the browser.

The terminal also prints the bar counts and top words.

## Opening the HTML Report

After running `main.py`, open `rap_analysis.html` from the project folder.

On Windows, you can also run:

```bash
start rap_analysis.html
```

## Updating the Analysis

Edit `MAGDABALIW.txt` or `Jonas.txt`, save the file, and run `python main.py`
again to regenerate the report.

## Generated Files

`rap_analysis.html`, `__pycache__/`, and `*.pyc` are generated files. They do
not need to be uploaded if the source `.py` and `.txt` files are already included.
