import tkinter as tk
from tkinter import ttk, messagebox
import requests

API_BASE_URL = "https://translate.argosopentech.com"
FALLBACK = {"Auto Detect":"auto","English":"en","Hindi":"hi","French":"fr","Spanish":"es",
"German":"de","Italian":"it","Portuguese":"pt","Russian":"ru","Japanese":"ja",
"Chinese":"zh","Arabic":"ar","Bengali":"bn","Tamil":"ta","Telugu":"te","Urdu":"ur"}

class TranslationService:
    def __init__(self, base_url=API_BASE_URL, api_key=""):
        self.base_url, self.api_key = base_url.rstrip("/"), api_key.strip()
    def languages(self):
        try:
            r=requests.get(self.base_url+"/languages",timeout=20); r.raise_for_status()
            data=r.json()
            result={x["name"]:x["code"] for x in data if x.get("name") and x.get("code")}
            return {"Auto Detect":"auto",**result}
        except (requests.RequestException,ValueError,KeyError):
            return FALLBACK.copy()
    def translate(self,text,source,target):
        if not text.strip(): raise ValueError("Please enter text to translate.")
        if source==target and source!="auto": raise ValueError("Choose different source and target languages.")
        payload={"q":text,"source":source,"target":target,"format":"text"}
        if self.api_key: payload["api_key"]=self.api_key
        r=requests.post(self.base_url+"/translate",data=payload,timeout=25); r.raise_for_status()
        result=r.json().get("translatedText")
        if not result: raise RuntimeError("The API returned no translated text.")
        return result

class App:
    def __init__(self,root):
        self.root=root; root.title("Language Translation Tool"); root.geometry("820x620")
        self.service=TranslationService(); self.langs=self.service.languages()
        top=ttk.Frame(root,padding=16); top.pack(fill="x")
        ttk.Label(top,text="Language Translation Tool",font=("Segoe UI",20,"bold")).pack(anchor="w")
        ttk.Label(top,text="Translate text between languages using an online translation API.").pack(anchor="w")
        lf=ttk.LabelFrame(root,text="Languages",padding=10); lf.pack(fill="x",padx=16,pady=8)
        names=sorted(self.langs); self.src=tk.StringVar(value="Auto Detect")
        self.dst=tk.StringVar(value="Hindi" if "Hindi" in self.langs else names[0])
        ttk.Label(lf,text="From").grid(row=0,column=0,sticky="w")
        ttk.Label(lf,text="To").grid(row=0,column=1,sticky="w")
        ttk.Combobox(lf,textvariable=self.src,values=names,state="readonly").grid(row=1,column=0,sticky="ew",padx=5)
        ttk.Combobox(lf,textvariable=self.dst,values=names,state="readonly").grid(row=1,column=1,sticky="ew",padx=5)
        ttk.Button(lf,text="Swap",command=self.swap).grid(row=1,column=2,padx=8)
        lf.columnconfigure(0,weight=1); lf.columnconfigure(1,weight=1)
        inp=ttk.LabelFrame(root,text="Enter text",padding=8); inp.pack(fill="both",expand=True,padx=16,pady=8)
        self.input=tk.Text(inp,height=7,wrap="word",font=("Segoe UI",11)); self.input.pack(fill="both",expand=True)
        bar=ttk.Frame(root,padding=10); bar.pack(fill="x")
        self.status=tk.StringVar(value="Ready")
        ttk.Button(bar,text="Translate",command=self.run).pack(side="left")
        ttk.Button(bar,text="Clear",command=self.clear).pack(side="left",padx=8)
        ttk.Label(bar,textvariable=self.status).pack(side="right")
        out=ttk.LabelFrame(root,text="Translated text",padding=8); out.pack(fill="both",expand=True,padx=16,pady=8)
        self.output=tk.Text(out,height=7,wrap="word",font=("Segoe UI",11),state="disabled")
        self.output.pack(fill="both",expand=True)
        ttk.Button(out,text="Copy translation",command=self.copy).pack(anchor="e",pady=6)
        ttk.Label(root,text="Requires internet access and a working LibreTranslate-compatible API.").pack(pady=5)
    def set_output(self,text):
        self.output.config(state="normal"); self.output.delete("1.0","end")
        self.output.insert("1.0",text); self.output.config(state="disabled")
    def run(self):
        try:
            self.status.set("Translating...")
            text=self.input.get("1.0","end").strip()
            result=self.service.translate(text,self.langs[self.src.get()],self.langs[self.dst.get()])
            self.set_output(result); self.status.set("Translation complete")
        except ValueError as e: messagebox.showwarning("Input",str(e)); self.status.set("Ready")
        except requests.RequestException as e:
            messagebox.showerror("API error","Could not reach the translation service. Check internet/API availability.\n"+str(e))
            self.status.set("API unavailable")
        except Exception as e: messagebox.showerror("Translation error",str(e)); self.status.set("Error")
    def swap(self):
        if self.src.get()=="Auto Detect":
            messagebox.showinfo("Swap","Select a specific source language first."); return
        a,b=self.src.get(),self.dst.get(); self.src.set(b); self.dst.set(a)
    def copy(self):
        text=self.output.get("1.0","end").strip()
        if text: self.root.clipboard_clear(); self.root.clipboard_append(text); self.status.set("Copied")
        else: messagebox.showinfo("Copy","No translation to copy.")
    def clear(self):
        self.input.delete("1.0","end"); self.set_output(""); self.status.set("Cleared")

if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
