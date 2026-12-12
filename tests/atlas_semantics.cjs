// Run with node tests/atlas_semantics.cjs. No browser dependencies or network.
const assert=require('node:assert/strict')
const script=require('node:fs').readFileSync(__dirname+'/../atlas.html','utf8')
  .split('<script>')[1].split('</script>')[0].replace(/loadGraph\(\)\s*$/,'')
const elements={}
const document={getElementById:id=>elements[id]??={style:{},dataset:{},setAttribute(){}},querySelectorAll:()=>[]}
const check=Function('document','window','innerWidth','innerHeight','assert',script+`
const types=['Fact','Idea','Project','Resource','Decision','Constraint']
const k={id:'I001',type:'Idea',name:'A concept',source_id:'initial',source:{title:'Journal',date:'2022',content:'Source'},status:'dormant'}
data={nodes:{I001:k},note:{id:'next'},changes:[],edges:[]}
assert.equal(new Set(types.map(type=>symbol({type},isBloom({type})))).size,6)
for(const type of types)assert.ok($('legend').innerHTML.includes(type))
inspect(k.id)
assert.match(panel.innerHTML,/Idea · Concept/)
assert.doesNotMatch(panel.innerHTML,/obstacle|blocker|feasib|dormant/i)
data.nodes.C004={...k,id:'C004',type:'Constraint',status:'active'}
data.edges.push({from_id:'C004',to_id:'I001',rel_type:'BLOCKS'})
inspect(k.id)
assert.match(panel.innerHTML,/Remaining obstacles/)
assert.equal(marks(k,30),'')
k.source_id='next'
assert.match(marks(k,30),/stroke-dasharray/)
data.changes=[{affected_id:k.id,impact_type:'CONTRADICTION',before_status:'active',after_status:'potentially-obsolete',trigger_id:'C004',path_steps:[]}]
assert.equal(marks(k,30).split('<circle').length,3)
k.source_id='initial'
assert.ok(marks(k,30)&&!marks(k,30).includes('stroke-dasharray'))
k.type='Fact'
inspect(k.id)
assert.match(panel.innerHTML,/Challenged claim/)
assert.match($('flowers').innerHTML,/Fact, Changed, Challenged/)
data.live={source:'other',changes:[]}
assert.equal(marks(k,30),'')
assert.ok(challenged(k))
`)
check(document,{},1400,850,assert)
console.log('PASS six identities, standalone idea, blocked idea, independent markers, challenged claim, next event')
