import {openai} from '@ai-sdk/openai';import {createGoogleGenerativeAI} from '@ai-sdk/google';import {streamText,convertToModelMessages,type UIMessage,type LanguageModel} from 'ai';
// Gemini (LLM_PROVIDER=gemini) or OpenAI; keys stay server-side in environment variables.
function model():LanguageModel|null{
 if(process.env.LLM_APPROVED!=='1')return null;
 if(process.env.LLM_PROVIDER==='gemini'){const key=process.env.GEMINI_API_KEY||process.env.GEMINI_API_KEY2||process.env.GEMINI_API_KEY1;return key&&process.env.GEMINI_MODEL?createGoogleGenerativeAI({apiKey:key})(process.env.GEMINI_MODEL):null}
 return process.env.OPENAI_MODEL&&process.env.OPENAI_API_KEY?openai(process.env.OPENAI_MODEL):null;
}
export async function POST(req:Request){
 const m=model();if(!m)return new Response('Approved provider configuration required',{status:503});
 const {messages}:{messages:UIMessage[]}=await req.json();
 if(!Array.isArray(messages)||messages.length>20)return new Response('Invalid chat',{status:400});
 // This localhost-only exercise accepts fictional text; remove obvious contact identifiers.
 const clean=messages.map(m=>({...m,parts:m.parts.filter(p=>p.type==='text').map(p=>p.type==='text'?{...p,text:p.text.slice(0,1000).replace(/[\w.+-]+@[\w.-]+\.[a-z]{2,}/gi,'[EMAIL]').replace(/\+?\d[\d .()-]{7,}\d/g,'[PHONE]')}:p)}));
 const result=streamText({model:m,system:'Answer fictional IT support questions briefly. Do not request personal data.',messages:await convertToModelMessages(clean),maxOutputTokens:400,maxRetries:1,abortSignal:AbortSignal.timeout(60000),
  providerOptions:{google:{thinkingConfig:{thinkingBudget:0}}}});return result.toUIMessageStreamResponse();
}
