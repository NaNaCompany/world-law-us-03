"""Verify new mixed legal types and replay all previous immutable public assertions."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from collections import Counter
import hashlib,importlib.util,json,re,sys,xml.etree.ElementTree as ET
from legacy_title18_view import run_previous_public_assertions
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us-03/';REL='source-releases/us-title18a-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=registry['documents']
assert len(docs)==registry['totalDocuments']==registry['sourceSnapshotRecords']==registry['distinctSourceIdentifiers']==5962 and registry['distinctCodeSections']==5863 and registry['compiledActSections']==26 and registry['federalCourtRules']==73 and registry['distinctRetainedBodyHashes']==5931
newraw=(ROOT/release['newCatalogPath']).read_bytes();assert sha(newraw)==release['newCatalogSha256']=='feeb0c7af09726dc570cd816f0ea294db66689165ee98c44a3fa69279237f74e'
new=json.loads(newraw)['documents'];snapshot=load(ROOT/release['previousMutableSnapshotPath']);old=[d for n in snapshot['aliases']['content/documents.json']['catalogs'] for d in load(ROOT/n)['documents']]
assert len(new)==99 and len(old)==5863 and docs==old+new and load(ROOT/'additions-catalog.json')==load(ROOT/'document-manifest.json')==registry
protectedraw=(ROOT/release['protectedManifestPath']).read_bytes();assert sha(protectedraw)==release['protectedManifestSha256'];protected=json.loads(protectedraw)['files']
for n,r in protected.items():assert (ROOT/n).is_file() and sha((ROOT/n).read_bytes())==r['sha256'] and (ROOT/n).stat().st_size==r['bytes'],('Protected original changed',n)
for n,h in release['sourceTemplateHashes'].items():assert sha((ROOT/n).read_bytes())==h
assert sha((ROOT/'scripts/source_projection_us_title18a.py').read_bytes())==release['newRendererSha256']=='96a38b29a3ce2824295ad4030d8e6a8673e1c7714c34d909b089a82b0eedf06d' and sha((ROOT/'scripts/source_projection_us_title18a-pins.json').read_bytes())==release['newPinsSha256']=='b84df57ed8df54a43f0fc4c8f1c0bc435a70154be6eec0ce17661ee9ce513823'
previous=run_previous_public_assertions(ROOT,release)
manifest=load(ROOT/'site-manifest.json');actual={f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*.html')};assert actual==set(manifest['pages']) and len(actual)==5986
def canonical(n):return BASE+('' if n=='index.html' else n[:-10] if n.endswith('/index.html') else n)
class HTML(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.canon=[];self.text=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t=='a' and 'href' in a:self.links.append(a['href'])
  if t=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
 def handle_data(self,t):self.text.append(t)
links=0;directories={}
for name in sorted(actual):
 raw=(ROOT/name).read_bytes();assert sha(raw)==manifest['pages'][name];html=raw.decode();q=HTML();q.feed(html);q.close();url=canonical(name);assert q.canon==[url]
 for token in ['G-2ZYSF0173P','GTM-NV2WWQXB','9f3423bb0d034d91bbe1a12afeff2429','ca-pub-9767176956440077','https://nanalab.kr/src_cdn/banner/astra.js','data-nana-publisher="gtm-noscript"','https://www.googletagmanager.com/ns.html?id=GTM-NV2WWQXB']:assert token in html,(name,token)
 assert html.index('data-nana-local-guard')<html.index('https://nanalab.kr/src_cdn/banner/astra.js')<html.index('pagead2.googlesyndication.com') and 'frame-src &apos;none&apos;' in html and 'connect-src &apos;self&apos;' in html
 assert not re.search(r'<meta[^>]+(?:name=["\']robots["\'][^>]+noindex|http-equiv=["\']refresh)',html,re.I)
 if name.startswith(REL) and name!=REL+'license/index.html':assert 'data-immutable-source-release="us-title18a-pl119-154-20261215"' in html;directories[name]=Counter(q.links)
 for href in q.links:
  target=urljoin(url,href)
  if target.startswith(BASE):
   rel=urlsplit(target).path[len(urlsplit(BASE).path):];f=ROOT/(rel+'index.html' if not rel or rel.endswith('/') else rel);assert f.is_file(),(name,href)
   if f.suffix=='.html':assert f.relative_to(ROOT).as_posix() in actual
   links+=1
assert len(directories)==4 and len({d['id'] for d in docs})==len({d['sourceIdentifier'] for d in docs})==len({d['sourceSnapshotIdentityKey'] for d in docs})==5962 and len({d['retainedStatutoryBodySha256'] for d in docs})==5931
assert len(sys.argv) in [1,5]
configs={16:{'count':4461,'source':'e99bf7d830263e4e1e306bf926ba2174ec486da60e74954a0e4f663f3fc233cc','negative':141},17:{'count':150,'source':'d362dc005efb2d32b861988a090c81520e5be7e5f7fe11f916315673fd58514d','negative':71},18:{'count':1252,'source':'1ce4a9e0431b93302168b3d6146c5862e09ce95a70e9e1b529fd26ffbc41b7c2','negative':132},'18a':{'count':99,'source':'fcc5809f248e3b1cea51546bf65c2d961b2c5bf4ca567a76012f64aa38e6eda1','negative':80}}
renderers={};private={}
for title,c in configs.items():
 spec=importlib.util.spec_from_file_location('source'+str(title),ROOT/('scripts/source_projection_us_title'+str(title)+'.py'));p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);renderers[title]=p
 if len(sys.argv)==5:
  task=Path(sys.argv[{16:1,17:2,18:3,'18a':4}[title]]).resolve();xmlname='title18-appendix-source.xml' if title=='18a' else 'title'+str(title)+'-source.xml';raw=(task/xmlname).read_bytes();assert sha(raw)==c['source'];source=ET.fromstring(raw);intake=load(task/'intake.json');review=load(task/'source-review.json');assert review['passed'] and review['privateSourcesProjected']==c['count'] and review['negativeCasesRejected']==c['negative']
  if title=='18a':
   assert sha((task/'source-review.json').read_bytes())==release['newSourceReviewSha256']=='af431cce92ba27116ef1d0fd692261e595cda5a6179799eb3840a205c33e9467' and load(task/'source-authority-reuse-review.json')['passedAuthorityAndScopedReuseReview'] and load(task/'nonbody-classification.json')['passed']
   sources={r['sourceSnapshotIdentityKey']:r for r in load(task/'body-profile.json')['documents']}
  else:sources={r['sourceSnapshotIdentityKey']:r for r in intake['documents'] if r['ownCodeSectionCandidate']}
  private[title]={'task':task,'nodes':{n.attrib.get('id'):n for n in source.iter() if p.local(n.tag) in ['section','courtRule']},'sources':sources,'review':{r['sourceSnapshotIdentityKey']:r for r in review['documents']}}
old_samples={'/us/usc/t18/s'+s for s in ['1162','922','921','1201','2702','4042','4352','1963','848','927','928','3290','2319']}
new_samples={'/us/usc/t18a/pl/91/538/s2','/us/usc/t18a/pl/96/456/s6',*('/us/usc/t18a/courtRules/Crim/rule'+s for s in ['1','6','16','49','58','62'])}
chars=leaves=omissions=negative=newchars=newleaves=newomissions=court=acts=0
for d in docs:
 title=d['codeTitle'];p=renderers[title];body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256'];html=(ROOT/d['localPath']).read_text();assert html.count(body)==1 and d['canonicalUrl']==BASE+d['localPath'] and d['documentLanguage']=='en' and d['machineTranslation'] is False and not re.search(r'<(?:table|img|svg|math)(?:\s|>)',body,re.I)
 q=HTML();q.feed(html);q.close();visible=''.join(q.text);assert d['sourceCredit'] in visible and d['versionLabel'] in visible;chars+=d['retainedStatutoryBodyNonWhitespaceCharacters']
 if title=='18a':
  assert 'href="'+BASE+REL+'license/">Source and reuse</a>' in html and 'href="https://www.copyright.gov/comp3/chap300/ch300-copyrightable-authorship.pdf#page=37"' in html and '<li>Title 18 Appendix</li>' in html
  assert d['sourceIdentifier'].startswith('/us/usc/t18a/') and d['sourceSnapshotIdentityKey']==d['sourceIdentifier']+'|'+d['sourceSectionXMLSha256'] and d['kind'] in ['compiled-act-section','federal-court-rule']
  court+=d['kind']=='federal-court-rule';acts+=d['kind']=='compiled-act-section'
  assert d['sourceSha256']==configs['18a']['source'] and d['archiveSha256']=='4fdb64a58da0a37795b2c92ddf8dcd325f7356db321fd70cf583d5363be62016' and d['sourceXMLCreatedMetadata']=='2026-12-07T09:58:01'
  assert d['sourceData']=='https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc18a@119-154.zip' and d['sourcePage'].startswith('https://uscode.house.gov/us/usc/119-154/t18a/')
  assert d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['releasePointDate']=='2026-12-02' and d['positiveLawTitleMetadataObserved'] is False and d['appendixPositiveLawMetadataObserved']=='no' and d['currentLegalForceCertified'] is False and d['authoritativePromulgatedOriginal'] is False and d['effectiveDate'] is None and d['originalExecutionDate'] is None
  assert d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['committeeEditorialNotesExcluded'] and not d['sourceReuseReview']['standardReferenceDataOrPrivateWorksLicensed'] and d['sourceReuseReview']['policy']=='US-government-legal-text-17USC105-government-edicts'
  assert not d['sourceAuthorityReview']['allCurrentProvisionsAssignedParentOriginalYear'] and not d['sourceAuthorityReview']['appendixCompilationPositiveLaw']
  if d['kind']=='federal-court-rule':assert d['sourceOriginalQualifiedTag'].endswith('}courtRule') and '/courtRules/Crim/' in d['sourceIdentifier'] and d['sourceAuthorityReview']['ruleSetEditionFacts']['officialJudiciaryPageSaysNotAmendedIn2026'] and not d['sourceAuthorityReview']['compiledActParent']
  else:assert d['sourceOriginalQualifiedTag'].endswith('}section') and '/pl/' in d['sourceIdentifier'] and d['sourceAuthorityReview']['compiledActParent']==d['specificLegalContainer']['sourceIdentifier'] and d['sourceAuthorityReview']['ruleSetEditionFacts'] is None
  for counts in directories.values():assert counts[d['canonicalUrl']]==1
  assert not d['officialSourceExcerpt'] and not d['sourceExcerptMediaReasons'] and not d['officialSourceCitationPresentationMappings'] and not d['sameWordingDifferentContext'] and not d['crossExistingSameWordingDifferentContext'] and not any(z['reason'] in ['table','figure','formula'] for z in d['omissions'])
  assert all(str(c['heading'] or c['sourceIdentifier']) in visible for c in d['sourceContext'] if not c['qualifiedTag'].endswith('}appendix'))
  newchars+=d['retainedStatutoryBodyNonWhitespaceCharacters']
 else:assert all(str(c['heading'] or c['sourceIdentifier']) in visible for c in d['sourceContext'])
 if private:
  v=private[title];key=d['sourceSnapshotIdentityKey'];r=v['review'][key];node=v['nodes'][v['sources'][key]['attributes']['id']];assert sha(ET.tostring(node,encoding='utf-8'))==d['sourceSectionXMLSha256'];tree=p.xml_tree(node);rendered,text,structured,omit=p.render(tree,d['sourcePage']);proof=p.verify_projection(tree,body);original=p.normative_body(node)
  assert rendered==body==load(v['task']/r['projectedBodyPath'])['html'] and structured==d['structuredRendering'] and omit==d['omissions'] and proof==d['projection'] and sha(original)==d['retainedStatutoryBodySha256'] and len(original)==d['retainedStatutoryBodyCharacters'] and len(''.join(original.split()))==d['retainedStatutoryBodyNonWhitespaceCharacters'] and d['sourceCredit']==r['sourceCredit'] and d['sourceContext']==r['sourceContext'] and r['sourceCreditContainerMatched']
  assert r['ownCompiledActOrCourtRuleBodyVerified'] if title=='18a' else r['retainedOwnCodeAndFactualNoticesReuseApproved']
  leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
  if title=='18a':newleaves+=proof['retainedLeaves'];newomissions+=proof['omittedSubtrees']
  def reject(bad):
   global negative
   try:p.verify_projection(tree,bad)
   except AssertionError:negative+=1
   else:raise AssertionError('Corrupted actual public body accepted')
  if d['sourceIdentifier'] in old_samples|new_samples:
   bad,n=re.subn(r'(<span data-ul="\d+">)',r'\1CORRUPTED',body,count=1);assert n==1 and html.replace(body,bad,1)!=html;reject(bad)
  if d['sourceIdentifier']=='/us/usc/t18/s922':
   token='Pub. L. 103–322';replacement='Pub. L. 103-322';assert body.count(token)==2;reject(body.replace(token,replacement,1));pos=body.rfind(token);reject(body[:pos]+replacement+body[pos+len(token):])
assert chars==11089009 and newchars==184659 and court==73 and acts==26
if private:assert leaves==282282 and omissions==11508 and newleaves==5827 and newomissions==187 and negative==23
urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')];assert len(urls)==len(set(urls))==5986 and set(urls)=={canonical(n) for n in actual}
fixed=[n.text for n in ET.parse(ROOT/REL/'sitemap.xml').findall('{*}url/{*}loc')];assert len(fixed)==len(set(fixed))==103 and set(fixed)=={d['canonicalUrl'] for d in new}|{BASE+REL+p for p in ['','en/','zh/','es/']}
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text() and BASE+'sitemap.xml' in (ROOT/'robots.txt').read_text()
pub=load(ROOT/'publication.json');assert pub['counts']==manifest['counts'] and pub['immutableReleaseDirectories'][:-1]==release['previousPublication']['immutableReleaseDirectories'] and pub['immutableReleaseDirectories'][-1]['sitemapURLs']==103 and pub['counts']['emptyStatusOnlySourceBlocksNotCounted']==731 and pub['counts']['ruleReferencePlaceholdersNotCounted']==69
files=[f for f in ROOT.rglob('*') if f.is_file()];capacity={'files':len(files),'candidateBytes':sum(f.stat().st_size for f in files),'largestFileBytes':max(f.stat().st_size for f in files)};assert capacity['candidateBytes']<700000000 and capacity['largestFileBytes']<95000000
result={'passed':True,'sourceSnapshotRecords':5962,'distinctSourceIdentifiers':5962,'codeSectionSnapshots':5863,'distinctRetainedBodyHashes':5931,'newSourceSnapshotRecords':99,'newCompiledActSections':26,'newFederalCourtRules':73,'htmlPages':5986,'sitemapURLs':5986,'immutableNewReleaseSitemapURLs':103,'internalLinksChecked':links,'privateOfficialSourcesReprojected':5962 if private else 0,'retainedLeaves':leaves,'positionOmissions':omissions,'newSourceCorruptionChecks':80 if private else 0,'actualPublicBodyCorruptionChecks':negative,'previousStrictPublicAssertionsPassed':previous['passed'],'previousReleaseHTMLChecked':5882,'allPrevious5863SourceRecordsBodiesFixedDirectoriesSitemapCatalogRenderersPinsTemplatesUnchanged':True,'newNormativeMediaOmissions':0,'newOwnRuleStatusesNotBodyPages':4,'newOutsideRepealRangeNotBodyPage':1,'newNoteContainedSectionNotBodyPage':1,'newDedicatedReuseLinksChecked':99,'allFourPublisherTagsAndNoscript':True,'localPreviewGuardBeforeNetworkScripts':True,'centralBookBannerInEveryHTML':True,'capacity':capacity,'humanLegalReview':False,'nationalCompletenessCertified':False,'currentLegalForceCertified':False}
if private:
 out=private['18a']['task']/'source-check.json';raw=(json.dumps(result,indent=2)+'\n').encode()
 if out.exists():assert out.read_bytes()==raw
 else:out.write_bytes(raw)
print(json.dumps(result),flush=True)
