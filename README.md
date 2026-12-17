<center>
    <h1>TDMINHNHAT CRYPTIC ANSWER</h1>
</center>

# A. SETUP
This repository is using the Google Gemini to build AI Assistant

1. Open the IDE or Text Editor to work (Optional, if you want to work in CLI, you can ignore this step).
2. Set up the <b>Docker</b> in your system (ignore if you want to run this repository directly)
2. Set up the <b>Python</b> in your system (in this case, the repository is using <b>Python 3.14.11</b> and add it into environment)
3. Setup libraries from the requirements file, follow the instruction below:
```commandline
pip install -r requirements.txt
```
4. Access the [Google Ai Studio](https://aistudio.google.com/api-keys) to create your Gemini API Key.
5. Create a new file with name ```.env ``` with the content follow the file ```.env.sample```

# B. HOW TO RUN LOCALLY

## Without Docker
1. Open your IDE or Text Editor to work (Ignore if you want to work with CLI).
2. Depending on your willing:
   1. With Text Editor, run the file ```main.py``` (remember, you must configure the <b>Google Gemini Key</b> before running)
   2. With CLI, on the root of the repository, type the command ```python main.py``` in your terminal to execute (remember, you must install <b>Python Environment</b> before executing this action)
3. Also, if you want to run the assistant to test <b>Quick sanity check</b>, you can run the file ```ask.py``` with follow the CLI instruction ```python ask.py```. The answer will be shown the console log (<i>this action can take a long time to execute due to <b>thinking</b>, please be honestly</i>)

## With Docker
1. Make sure that your system has been installed <b>Docker</b>
2. Open the Terminal in the root repository and execute the CLI: ```docker build -t [docker name] .``` (Replace "docker name" with any name you want)
3. Then, execute this CLI more: ```docker run -rm -e GEMINI_API_KEY=[your Google Gemini Key] -e FILE_SEARCH_STORE=[your FILE_SEARCH_STORE key] [docker name]``` (<i>Prepare and put your <b>GEMINI_API_KEY</b> and <b>FILE_SEARCH_STORE</b> in CLI, the "docker name" should be same as the "docker name" previous command, you can get "FILE_SEARCH_STORE" for running the first time in <b>Without Docker</b>, the new will be generated in log</i>)

# C. LINK TO DAILY JOB LOGS
This repository is using CI to set up the job daily for running this task. You can find the log job history in here: [GitHub Job History List](https://github.com/TDMinhNhat/tdminhnhat_cryptic/actions) (<i>this repository is configured <b>GitHub Action</b> for running CI task</i>)

# D. ANSWER QUESTION

## Part 2: Build AI Assistant & Programmatically Load Vector Store

### 2.1 Chunking strategy
Static chunking: 400 tokens per chunk, 50 tokens overlap.
- Support articles are short, so 400 tokens usually holds a complete how-to section.
- The large overlap keeps consecutive steps together instead of splitting them.
- Each file starts with an `Article URL:` line, so the first chunk carries the source link for citations.

### 2.2 Quick sanity check (Screenshot)

Due to requiring billing for the account using OpenAI, I decide to use Google Gemini to execute this task. Actually, I will use the Google Gemini on the website to playground, but I didn't find the searching from the data that I provide. So, I will execute this on my Python code instead website.

![santity_check](./images/answer.png)