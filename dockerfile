FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install -r requirements.txt
RUN python -c "import nltk; nltk.download('vader_lexicon')"

COPY . .

EXPOSE 5000

CMD [ "python" ,"app.py"]