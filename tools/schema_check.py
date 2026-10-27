#!/usr/bin/env python3
"""Offline validator for the documented JSON Schema subset used in this repository.
Supports local $ref/$defs, type, const/enum, oneOf/anyOf, required, properties,
additionalProperties, items, min/maxItems, minimum/maximum, pattern, minLength.
Unknown assertion keywords fail closed at schema-authoring time; annotations ignored.
This validates structure, never provenance authenticity or language semantics.
"""
import re
ANNOTATIONS={'$schema','$id','title','description','$comment','default','examples'}
SUPPORTED=ANNOTATIONS|{'$ref','$defs','type','const','enum','oneOf','anyOf','required','properties','additionalProperties','items','minItems','maxItems','minimum','maximum','pattern','minLength'}
def validate(value,schema,root=None,path='$'):
 root=schema if root is None else root;out=[]
 if schema is True:return []
 if schema is False:return [path+': forbidden']
 unknown=set(schema)-SUPPORTED
 if unknown:raise ValueError('Unsupported schema keywords: '+','.join(sorted(unknown)))
 if '$ref' in schema:
  ref=schema['$ref'];assert ref.startswith('#/'), 'Only local refs supported'
  target=root
  for part in ref[2:].split('/'):target=target[part.replace('~1','/').replace('~0','~')]
  out+=validate(value,target,root,path)
 for kind in ('oneOf','anyOf'):
  if kind in schema:
   good=sum(not validate(value,s,root,path) for s in schema[kind])
   failed=(good!=1) if kind=='oneOf' else (good==0)
   if failed:out.append(path+': '+kind+' failed')
 types={'object':lambda x:isinstance(x,dict),'array':lambda x:isinstance(x,list),'string':lambda x:isinstance(x,str),'integer':lambda x:type(x)==int,'number':lambda x:type(x) in (int,float),'boolean':lambda x:type(x)==bool,'null':lambda x:x is None}
 if 'type' in schema:
  ts=schema['type'] if isinstance(schema['type'],list) else [schema['type']]
  if not any(types[t](value) for t in ts):return out+[path+': type mismatch']
 if 'const' in schema and value!=schema['const']:out.append(path+': const mismatch')
 if 'enum' in schema and value not in schema['enum']:out.append(path+': invalid enum')
 if isinstance(value,dict):
  for k in schema.get('required',[]):
   if k not in value:out.append(path+': missing '+k)
  for k,v in value.items():
   s=schema.get('properties',{}).get(k,schema.get('additionalProperties',True))
   out+=validate(v,s,root,path+'/'+k)
 if isinstance(value,list):
  if len(value)<schema.get('minItems',0) or len(value)>schema.get('maxItems',len(value)):out.append(path+': array length')
  for i,v in enumerate(value):out+=validate(v,schema.get('items',True),root,path+'/'+str(i))
 if isinstance(value,str):
  if len(value)<schema.get('minLength',0):out.append(path+': string length')
  if 'pattern' in schema and not re.search(schema['pattern'],value):out.append(path+': pattern mismatch')
 if type(value) in (int,float):
  if value<schema.get('minimum',value) or value>schema.get('maximum',value):out.append(path+': numeric bounds')
 return out
