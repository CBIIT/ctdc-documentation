// Extract display elements and GraphQL queries from crdc-ctdc-ui src/bento configs.
import fs from 'fs'; import path from 'path';
import {parse} from '@babel/parser'; import _t from '@babel/traverse';
import {parse as gparse} from 'graphql';
const traverse=_t.default?.default||_t.default||_t;
const dir=process.argv[2];
const SKIP=/test|_OLD|adminData|profileData|loginData|authProviderData|sysinfo|globalFooter|globalHeader|navigationBar|requestAccess|aboutPages|siteWideConfig|userDetailView|jbrowse|tableDownloadCSV/;
const lit=n=>!n?undefined:n.type==='StringLiteral'?n.value:n.type==='BooleanLiteral'?n.value:n.type==='NumericLiteral'?n.value:n.type==='Identifier'?'@'+n.name:n.type==='TemplateLiteral'&&n.expressions.length===0?n.quasis.map(q=>q.value.cooked).join(''):undefined;
const props=o=>{const r={};for(const p of o.properties){if(!p.key)continue;const k=p.key.name??p.key.value;r[k]=lit(p.value);}return r;};
function flatten(sel,prefix,out){for(const s of sel.selections||[]){if(s.kind!=='Field')continue;const name=s.name.value,alias=s.alias?.value;const p=prefix?prefix+'.'+(alias||name):(alias||name);if(s.selectionSet){out.push({path:p,leaf:false,name});flatten(s.selectionSet,p,out);}else out.push({path:p,leaf:true,name});}}
const out={elements:[],queries:{}};
for(const f of fs.readdirSync(dir).filter(f=>f.endsWith('.js')&&!SKIP.test(f))){
  const src=fs.readFileSync(path.join(dir,f),'utf8');
  const ast=parse(src,{sourceType:'module',plugins:['jsx']});
  traverse(ast,{
    TaggedTemplateExpression(p){ if(p.node.tag.name!=='gql')return; const decl=p.findParent(x=>x.isVariableDeclarator()); const name=decl?.node.id.name||'(inline)';
      const text=p.node.quasi.quasis.map(q=>q.value.cooked).join(' ');
      try{const doc=gparse(text); for(const d of doc.definitions){ if(!d.selectionSet)continue; for(const s of d.selectionSet.selections){ if(s.kind!=='Field')continue; const fields=[]; if(s.selectionSet)flatten(s.selectionSet,'',fields);
        (out.queries[f+'::'+name] ||= []).push({root:s.name.value,alias:s.alias?.value,fields,line:p.node.loc.start.line}); }}}catch(e){(out.queries[f+'::'+name] ||= []).push({error:String(e).slice(0,120)});}
    },
    ObjectExpression(p){ const own=props(p.node); const field=own.dataField??own.datafield??own.dataName; if(typeof field!=='string')return;
      const ctx=[]; let a=p.parentPath;
      while(a){ if(a.isObjectExpression()){ const pr=props(a.node); const keep={}; for(const k of ['name','title','tableID','paginationAPIField','api','dataKey','label','section','tabIndex','apiPath','paginationAPIFieldDesc']) if(pr[k]!==undefined) keep[k]=pr[k]; if(Object.keys(keep).length) ctx.push(keep);} 
        if(a.isVariableDeclarator()){ctx.push({export:a.node.id.name});break;} a=a.parentPath; }
      out.elements.push({file:f,line:p.node.loc.start.line,own,ctx});
    }});
}
fs.writeFileSync(process.argv[3],JSON.stringify(out,null,1));
console.log(out.elements.length,'elements',Object.keys(out.queries).length,'queries');
