/** Circuitos cerrados a partir de los extremos exactos del inventario B01. */
import assert from 'node:assert/strict'

export function circuits(tramos,alts,profiles,nodes,{pont=false}={}){
  const graph=new Map(),edges=new Map(),used=new Set()
  const profile=new Map(profiles.map(r=>[r.Tramo,r.Resultado]))
  if(pont){
    // Los perfiles archivados se mantienen como control de la entrega anterior.
    for(const [suffix,ref] of [['151043682-02','Aproximación'],['802728494-01','Sin alternativa local'],['802728495-01','Sin alternativa local']]){
      const id='B01-T2011-'+suffix
      assert.equal(profile.get(id),ref)
      profile.set(id,'Directo')
    }
  }
  const detours=new Map(alts.filter(r=>r.tipo==='Desvío').map(r=>[r.id,r.xy]))
  const barriers=new Set(nodes.filter(r=>r.Barrera).map(r=>String([+r.X,+r.Y])))
  const excluded=[]
  assert.equal(profile.size,tramos.length)
  for(const t of tramos){
    const status=profile.get(t.id)
    assert(status)
    if(t.acceso==='restringido' || !['Directo','Desvío'].includes(status)){
      excluded.push({id:t.id,acceso:t.acceso,status})
      continue
    }
    const xy=status==='Directo'?t.xy:detours.get(t.id)
    assert.deepEqual(xy[0],t.xy[0])
    assert.deepEqual(xy.at(-1),t.xy.at(-1))
    edges.set(t.id,{id:t.id,tipo:status,xy,lote:t.lote,acceso:t.acceso})
    // Cada lado de una barrera termina en un nodo distinto, incluso si comparte XY.
    const keys=[xy[0],xy.at(-1)].map((q,i)=>barriers.has(String(q))?t.id+'#'+i:String(q))
    for(const i of [0,1]){
      if(!graph.has(keys[i]))graph.set(keys[i],[])
      graph.get(keys[i]).push({id:t.id,reverse:i===1,to:keys[1-i]})
    }
  }
  const groups=[]
  for(const origin of graph.keys()){
    const steps=[]
    function visit(node){
      for(const {id,reverse,to} of graph.get(node)){
        if(used.has(id))continue
        used.add(id)
        steps.push({id,reverse})
        visit(to)
        steps.push({id,reverse:!reverse})
      }
    }
    visit(origin)
    if(!steps.length)continue
    const items=steps.map(s=>edges.get(s.id))
    const lots=[...new Set(items.map(r=>r.lote))].sort()
    groups.push({origin,lots,steps,estimated:items.filter(r=>r.acceso==='estimado').length/2})
  }
  assert.equal(used.size,edges.size)
  assert.equal(edges.size,pont?666:663)
  groups.sort((a,b)=>b.steps.length-a.steps.length)
  return {groups,excluded,edges:[...edges.values()]}
}
