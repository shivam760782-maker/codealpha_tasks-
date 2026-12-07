import json, re
from pathlib import Path
import tkinter as tk
from tkinter import ttk, scrolledtext
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

FAQ_FILE=Path(__file__).resolve().parent/"faq_data.json"
THRESHOLD=0.16

def preprocess(text):
    text=text.lower()
    text=re.sub(r"[^a-z0-9\\s]"," ",text)
    return re.sub(r"\\s+"," ",text).strip()

class FAQEngine:
    def __init__(self,path=FAQ_FILE):
        self.path=Path(path)
        self.faqs=json.loads(self.path.read_text(encoding="utf-8"))
        self._fit()
    def _fit(self):
        self.questions=[preprocess(x["question"]) for x in self.faqs]
        self.vectorizer=TfidfVectorizer(ngram_range=(1,2),stop_words="english")
        self.matrix=self.vectorizer.fit_transform(self.questions)
    def answer(self,question):
        q=preprocess(question)
        if not q: return "Please enter a question.",0.0
        vector=self.vectorizer.transform([q])
        scores=cosine_similarity(vector,self.matrix).flatten()
        i=int(scores.argmax()); score=float(scores[i])
        if score<THRESHOLD:
            return ("Sorry, I could not find a close FAQ match. Try asking about AI, Python, NLP or machine learning.",score)
        return self.faqs[i]["answer"],score
    def add_faq(self,question,answer):
        if not question.strip() or not answer.strip(): raise ValueError("Question and answer are required.")
        self.faqs.append({"question":question.strip(),"answer":answer.strip()})
        self.path.write_text(json.dumps(self.faqs,indent=2,ensure_ascii=False),encoding="utf-8")
        self._fit()

class ChatApp:
    def __init__(self,root):
        self.root=root; root.title("FAQ Chatbot"); root.geometry("760x620")
        self.engine=FAQEngine()
        head=ttk.Frame(root,padding=15); head.pack(fill="x")
        ttk.Label(head,text="FAQ Chatbot",font=("Segoe UI",20,"bold")).pack(anchor="w")
        ttk.Label(head,text="NLP-powered FAQ matching using TF-IDF and cosine similarity.").pack(anchor="w")
        self.chat=scrolledtext.ScrolledText(root,wrap="word",state="disabled",font=("Segoe UI",10),padx=10,pady=10)
        self.chat.pack(fill="both",expand=True,padx=15,pady=8)
        self.chat.tag_config("user",foreground="#174EA6",font=("Segoe UI",10,"bold"))
        self.chat.tag_config("bot",foreground="#137333",font=("Segoe UI",10,"bold"))
        row=ttk.Frame(root,padding=12); row.pack(fill="x")
        self.text=tk.StringVar(); self.entry=ttk.Entry(row,textvariable=self.text,font=("Segoe UI",11))
        self.entry.pack(side="left",fill="x",expand=True,padx=(0,8))
        self.entry.bind("<Return>",lambda event:self.send())
        ttk.Button(row,text="Send",command=self.send).pack(side="right")
        ttk.Label(root,text=f"Loaded FAQs: {len(self.engine.faqs)}").pack(anchor="e",padx=18,pady=6)
        self.message("Bot","Hello! Ask me about AI, Python, NLP, machine learning or programming.")
    def message(self,speaker,text):
        self.chat.config(state="normal")
        self.chat.insert("end",speaker+": ", "user" if speaker=="You" else "bot")
        self.chat.insert("end",text+"\\n\\n")
        self.chat.config(state="disabled"); self.chat.see("end")
    def send(self):
        q=self.text.get().strip()
        if not q:return
        self.text.set(""); self.message("You",q)
        answer,score=self.engine.answer(q)
        if score>=THRESHOLD: answer+=f"\\n\\n(Match score: {score:.2f})"
        self.message("Bot",answer)

if __name__=="__main__":
    root=tk.Tk(); ChatApp(root); root.mainloop()
