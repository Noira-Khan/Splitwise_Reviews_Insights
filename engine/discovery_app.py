import json, os, re, base64
from pathlib import Path
import tag_items as tagger
from uuid import uuid4
import streamlit as st

ROOT=Path(__file__).parent
def read(name):
    return (ROOT/name).read_text(encoding="utf8")

def read_exact(name):
    return (ROOT/name).read_bytes().decode("utf8")

def dataset():
    data=json.loads(read("data.json"))
    data['study']=json.loads(read('study.json'))
    data['notes']=read('audit.md')
    data['docs']={
        'survey':{'name':'survey_answers_anonymous.csv','text':read_exact('survey_answers_anonymous.csv')},
        'labeller':{'name':'golden_labeller.html','text':read_exact('golden_labeller.html')},
        'evidence':{'name':'evidence_log.md','text':read_exact('evidence_log.md')},
    }
    data['links']={
        'survey':'https://docs.google.com/spreadsheets/d/1Te4NDhOquFJx3uBTR0_qn2oXYEBHk5r2/edit?usp=drive_link&ouid=107545470442705313990&rtpof=true&sd=true',
        'evidence':'https://docs.google.com/document/d/1ZyTYVy77kHSY_Pc9kK7c25oRlgc-940Y/edit?usp=drive_link&ouid=107545470442705313990&rtpof=true&sd=true',
    }
    data['rules']=tagger.schema['properties']['results']['items']['properties']
    data['model']=tagger.MODEL
    data['system']=tagger.SYSTEM
    data['personal']=False
    return data

def diagram():
    return "data:image/webp;base64,"+base64.b64encode((ROOT/'mermaid-diagram.webp').read_bytes()).decode()

def offline():
    payload=json.dumps(dict(dataset(),personal=True,codebook=tagger.CODEBOOK,version=tagger.PROMPT_VERSION),ensure_ascii=False).replace('<',r'\u003c')
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Splitwise Discovery</title><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="connect-src https://api.groq.com"><style>body{margin:0;padding:0 15px}'+read('style.css')+'</style>'
        '<main id="sw"></main><script>'+(read('dashboard.js').replace('/*QMODULE*/',read('questions.js')))+
        f"\nstart(document.getElementById('sw'),{payload},'{diagram()}',null,location.hash==='#evidence'?2:location.hash==='#workflow'?4:0)</script></html>")

def classify(text,source):
    if not isinstance(text,str) or not 8<=len(text)<=3000 or re.search(r'\S+@\S+|(?:\d[ -]?){9,}|https?://',text,re.I):
        raise ValueError('Use at least eight characters without emails, phone numbers, UPI IDs or links.')
    if source not in tagger.schema['properties']['results']['items']['properties']['source_type']['enum']:
        raise ValueError('Choose a valid source.')
    rid="test-"+uuid4().hex[:12]
    result=tagger.tag_preview(text,source,rid)
    if result.get('source_type')!=source or result.get('id')!=rid:
        raise tagger.GroqError('Groq returned tags that do not match the existing schema. Retry or use the local classifier.')
    return dict(result,prompt_version=tagger.PROMPT_VERSION)

def main():
    st.set_page_config(page_title="Splitwise Discovery",layout="centered")
    st.html("<style>.block-container{padding:2.8rem 1rem 0;max-width:960px}</style>")
    key=tagger.api_key()
    js=read("dashboard.js").replace("/*QMODULE*/",read("questions.js"))+"""
export default function(component){
 const {parentElement,data,setTriggerValue}=component
 const root=parentElement.querySelector('#sw')
 if(!root.reply){
    root.reply=start(root,data.db,data.img,data.live?x=>setTriggerValue('tag',x):null,data.first)
 }
 if(data.answer && data.answer.token!==root.last){root.last=data.answer.token;root.reply(data.answer)}
}
"""
    hosted_css=read("style.css")+"\n#sw nav{top:60px} #sw,#sw .lab{scroll-margin-top:116px}"
    ui=st.components.v2.component("splitwise_research",html='<main id="sw"></main>',css=hosted_css,js=js)
    def on_tag():
        req=st.session_state['discovery'].tag
        if not req:return
        answer={'token':req['token']}
        try:
            if not key:
                raise tagger.GroqError('GROQ_API_KEY is not configured. Add it to Streamlit secrets or the environment and restart the app.')
            answer['obj']=classify(req['text'],req.get('source'))
        except (tagger.GroqError,ValueError) as e:
            answer['error']=str(e)
        except Exception:
            answer['error']='Could not tag this text. Check the connection and wording, then retry.'
        st.session_state['answer']=answer
    ui(key="discovery",data={'db':dataset(),'img':diagram(),'live':bool(key),'answer':st.session_state.get('answer'),
        'first':{'evidence':2,'golden':3,'audit':3,'survey':1,'workflow':4,'research':5}.get(st.query_params.get('view'),0)},on_tag_change=on_tag)

if __name__=='__main__':main()
