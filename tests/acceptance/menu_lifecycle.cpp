// SPDX-License-Identifier: MIT
#include "menu/spatial_menu.h"
#include "menu/burnout_menu_adapter.h"
#include "temporal/eye_buffers.h"
#include "temporal/sdl_depth_plan.h"
#include "menu/panel_store.h"
#include "menu/feedback_gate.h"
#include "temporal/pair_retention.h"
#include "menu/raster.h"
#include "menu/input_route.h"
#include "menu/head_relative.h"
#include "temporal/deferred_history.h"
#include "menu/lifecycle.h"
#include "menu/event_sources.h"
#include <cstdio>
#include <limits>
#include <string>
#include <cstdlib>
using namespace b3menu;
unsigned checks=0;
#define CHECK(x) do{++checks;if(!(x)){std::fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x);std::exit(1);}}while(false)
bool close_enough(double a,double b){return std::abs(a-b)<1e-8;}
struct Rig {Input in;Panel panel;Interaction menu;Options options;
 Rig(){in.visible=in.paused=in.focused=true;in.epoch=1;in.now=1;in.layout.rows=4;in.hands[0].tracked=true;in.hands[0].aim.position={0,.315,0};in.hands[0].grip_pose.position={-.2,0,0};step();step();}
 Output step(double dt=.016){in.now+=dt;return menu.update(in,panel,options);}
};
b3temporal37::Pair pair(){using namespace b3temporal37;Pair p;p.frame=1;p.epoch=1;p.device=5;p.context=4;p.render_width=1000;p.render_height=800;p.output_width=2000;p.output_height=1600;p.immutable_draw_snapshot=p.external_scope_qualified=p.vendor_qualified=true;
 for(unsigned h=0;h<2;h++){auto& e=p.eyes[h];e.dense_motion=e.previous_geometry=true;std::array<Image*,5> a{&e.color,&e.source_depth,&e.depth,&e.motion,&e.output};for(unsigned k=0;k<5;k++){auto& b=*a[k];b.image=1+h*5+k;b.view=21+h*5+k;b.device=p.device;b.epoch=p.epoch;b.frame=p.frame;b.eye=h;b.visibility=12;b.width=k==4?p.output_width:p.render_width;b.height=k==4?p.output_height:p.render_height;b.samples=1;b.format=k==0||k==4?Format::Color:k==1?Format::Depth:k==2?Format::FloatDepth:Format::MotionRG;b.sampled=b.stored=b.retained=true;}}
 return p;
}
int main(){
 // Projection/hit math is invariant under the same rigid transform of panel/ray.
 for(int i=-15;i<=15;i++)for(int j=-10;j<=10;j++){double angle=i*.08;Pose basis{{i*.02,j*.02,.1},{0,std::sin(angle/2),0,std::cos(angle/2)}};Panel p;p.pose=compose(basis,p.pose);Pose aim=compose(basis,Pose{{0,.315,0},{}});auto h=intersect(p,aim,{4,0,12});CHECK(h.hit());CHECK(h.row==0);CHECK(close_enough(h.distance,1.8));auto identity=compose(basis,inverse(basis));CHECK(length(identity.position)<1e-8);CHECK(valid(identity.orientation));}
 {Panel p;Pose aim;aim.orientation={0,1,0,0};CHECK(!intersect(p,aim,{4}).hit());aim={};aim.position.z=-2;CHECK(!intersect(p,aim,{4}).hit());p.width=std::numeric_limits<double>::quiet_NaN();CHECK(!intersect(p,{},{}).hit());}
 {Layout l{40,20,12};CHECK(l.row(.18)==20);CHECK(l.row(.879)==31);CHECK(l.row(.88)==-1);CHECK(l.row(.10)==-1);}
 // Entering with held buttons must drain until neutral; no accidental confirm.
 {Interaction m;Panel p;Input in;in.visible=in.paused=in.focused=true;in.epoch=1;in.now=1;in.layout.rows=4;in.hands[0].tracked=true;in.hands[0].aim.position.y=.315;in.hands[0].trigger=true;m.update(in,p);in.now+=.016;CHECK(m.update(in,p).action==Action::None);in.hands[0].trigger=false;in.now+=.016;m.update(in,p);in.hands[0].trigger=true;in.now+=.016;auto o=m.update(in,p);CHECK(o.action==Action::Choose);CHECK(o.row==0);CHECK(o.pointers[0].hit);CHECK(o.feedback[0].amplitude>=.3);in.now+=.016;CHECK(m.update(in,p).action==Action::None);}
 {Rig r;r.in.hands[0].confirm=true;auto o=r.step();CHECK(o.action==Action::Choose);r.in.hands[0].confirm=false;r.step();r.in.hands[0].back=true;CHECK(r.step().action==Action::Back);}
 {Rig r;r.in.hands[0].aim.position.x=-.5;r.in.hands[0].trigger=true;CHECK(r.step().action==Action::Decrease);}
 {Rig r;r.in.hands[0].aim.position.x=.5;r.in.hands[0].trigger=true;CHECK(r.step().action==Action::Increase);}
 {Rig r;r.panel.locked=true;r.in.hands[0].grip=true;r.step();CHECK(!r.menu.dragging());}
 // Rigid grab preserves relative pose and commits only when the owner releases.
 {Rig r;const auto original=r.panel;r.in.hands[0].grip=true;CHECK(r.step().feedback[0].amplitude>0);CHECK(r.menu.dragging());r.in.hands[0].grip_pose.position.x+=.3;auto o=r.step();CHECK(o.changed);CHECK(close_enough(r.panel.pose.position.x,.3));CHECK(!o.save);r.in.hands[0].grip=false;o=r.step();CHECK(o.save&&o.released);CHECK(!r.menu.dragging());CHECK(close_enough(original.width,r.panel.width));}
 // Grip scale, hand transfer, and cancel restore the entire initial drag.
 {Rig r;r.in.hands[1].tracked=true;r.in.hands[1].aim.position={.1,.315,0};r.in.hands[1].grip_pose.position={.2,0,0};r.step();r.in.hands[0].grip=true;r.step();r.in.hands[1].grip=true;r.step();r.in.hands[1].grip_pose.position.x=.4;r.step();CHECK(close_enough(r.panel.width,2.1));const auto before=r.panel;r.in.hands[0].grip=false;r.step();CHECK(close_enough(r.panel.width,before.width));CHECK(length(r.panel.pose.position-before.pose.position)<1e-8);r.in.hands[1].back=true;r.step();CHECK(close_enough(r.panel.width,1.4));CHECK(length(r.panel.pose.position-Vec{0,0,-1.8})<1e-8);CHECK(!r.menu.dragging());}
 {Rig r;r.in.hands[0].aim.position={-.68,.51,0};CHECK(intersect(r.panel,r.in.hands[0].aim,r.in.layout).part==Part::Corner);r.in.hands[0].grip=true;r.step();r.in.hands[0].grip_pose.position.x-=.25;r.step();CHECK(r.panel.width>1.4);CHECK(r.panel.width<=2.5);}
 for(int fault=0;fault<5;fault++){Rig r;r.in.hands[0].grip=true;r.step();r.in.hands[0].grip_pose.position.x+=.25;r.step();CHECK(r.panel.pose.position.x>.2);if(fault==0)r.in.focused=false;if(fault==1)r.in.paused=false;if(fault==2)r.in.hands[0].tracked=false;if(fault==3)++r.in.epoch;auto o=r.step(fault==4?.5:.016);CHECK(!r.menu.dragging());CHECK(!o.save);CHECK(o.action==Action::None);CHECK(close_enough(r.panel.pose.position.x,0));CHECK(o.feedback[0].amplitude==0);}
 {Rig r;r.options.haptics=false;r.in.hands[0].trigger=true;auto o=r.step();CHECK(o.action==Action::Choose);CHECK(o.feedback[0].amplitude==0);r.options.laser=false;r.in.hands[0].trigger=false;CHECK(!r.step().pointers[0].visible);}
 {Rig r;r.in.hands[0].trigger=true;CHECK(r.step().feedback[0].amplitude>0);r.in.hands[0].trigger=false;r.step();r.in.hands[0].trigger=true;CHECK(r.step().feedback[0].amplitude==0);}
 {xrmenu::Menu m;Output o;o.action=Action::Back;CHECK(dispatch_for_CPU_test(m,o)==xrmenu::Action::Close);b3gfx::xr::Frame f;f.focused=true;f.hands[0].active=f.hands[0].grip_tracked=true;f.hands[0].anchor=true;auto in=input(f,true,true,1,1,m);CHECK(in.hands[0].confirm);CHECK(in.layout.rows==int(m.rows().size()));}
 {Rig r;r.in.hands[0].grip=true;r.step();r.in.hands[0].grip_pose.position.x=.2;r.step();r.options.grabbing=false;auto o=r.step();CHECK(!r.menu.dragging());CHECK(!o.save);CHECK(close_enough(r.panel.pose.position.x,0));}
 {Rig r;r.in.hands[0].grip=true;r.step();r.panel.locked=true;r.step();CHECK(!r.menu.dragging());CHECK(r.panel.locked);}
 {xrmenu::Menu m;m.page=xrmenu::Page::Hud;Output o;o.action=Action::Close;CHECK(dispatch_for_CPU_test(m,o)==xrmenu::Action::Close);}
 using namespace b3temporal37;
 auto good=pair();CHECK(qualify(good)==Failure::None);CHECK(decide(good,true).temporal);CHECK(!decide(good,true).rerender_unjittered);
 for(unsigned eye=0;eye<2;eye++)for(unsigned kind=0;kind<5;kind++)for(unsigned fault=0;fault<9;fault++){
  auto p=good;std::array<Image*,5> all{&p.eyes[eye].color,&p.eyes[eye].source_depth,&p.eyes[eye].depth,&p.eyes[eye].motion,&p.eyes[eye].output};auto& b=*all[kind];
  if(fault==0)b.epoch++;if(fault==1)b.frame++;if(fault==2)b.eye=1-eye;if(fault==3)b.device++;if(fault==4)b.width++;if(fault==5)b.retained=false;if(fault==6)b.stored=false;if(fault==7)b.image=0;if(fault==8)b.view=0;
  CHECK(qualify(p)!=Failure::None);CHECK(!decide(p,true).temporal);CHECK(decide(p,true).rerender_unjittered);CHECK(!decide(p,false).rerender_unjittered);
 }
 for(int fault=0;fault<8;fault++){auto p=good;if(fault==0)p.eyes[1].dense_motion=false;if(fault==1)p.eyes[1].previous_geometry=false;if(fault==2)p.eyes[1].depth.visibility++;if(fault==3)p.eyes[1].source_depth.sampled=false;if(fault==4)p.eyes[1].motion.image=p.eyes[0].motion.image;if(fault==5)p.external_scope_qualified=false;if(fault==6)p.vendor_qualified=false;if(fault==7)p.eyes[1].jitter_x=.25;CHECK(qualify(p)!=Failure::None);}
 {auto m=motion({0,0,0,1},{.2,.2,0,1},1000,800);CHECK(m.valid);CHECK(close_enough(m.x,100));CHECK(close_enough(m.y,-80));CHECK(!motion({0,0,0,0},{0,0,0,1},1000,800).valid);}
 for(unsigned samples:{1u,2u,4u,8u}){auto p=depth_plan(1000,800,samples,true);CHECK(p.valid);CHECK(p.store==SDL_GPU_STOREOP_STORE);CHECK(!p.cycle);CHECK((p.source.usage&SDL_GPU_TEXTUREUSAGE_SAMPLER)!=0);CHECK(p.motion.format==SDL_GPU_TEXTUREFORMAT_R16G16_FLOAT);CHECK(p.resolved.sample_count==SDL_GPU_SAMPLECOUNT_1);}
 CHECK(!depth_plan(1000,800,4,false).valid);CHECK(!depth_plan(1000,800,3,true).valid);CHECK(!depth_plan(0,800,4,true).valid);


 // Visible row rectangles and laser targets share one z-order/layout generation.
 {Layout layout{30,12,12,3};std::vector<std::string> labels(30,"ROW");const auto widgets=layout.widgets(labels,17);Panel panel;
  for(const auto& w:widgets){if(w.target.part==Part::Body&&w.target.row<0)continue;const double u=(w.bounds.x0+w.bounds.x1)/2,v=(w.bounds.y0+w.bounds.y1)/2;Pose aim;aim.position={(u-.5)*panel.width,(.5-v)*panel.width*panel.aspect,0};const auto hit=intersect(panel,aim,layout);CHECK(hit.part==w.target.part);CHECK(hit.row==w.target.row);CHECK(hit.corner==w.target.corner);if(w.target.row>=0)CHECK(w.selected==(w.target.row==17));}
  auto next=layout;next.page++;CHECK(next.identity()!=layout.identity());next=layout;next.first++;CHECK(next.identity()!=layout.identity());
 }
 {Rig r;r.in.hands[0].trigger=true;CHECK(r.step().action==Action::Choose);r.in.layout.page++;CHECK(r.step().action==Action::None);CHECK(r.step().action==Action::None);r.in.hands[0].trigger=false;r.step();r.in.hands[0].trigger=true;CHECK(r.step().action==Action::Choose);}
 // Profile writes are confined to this disposable CPU fixture, never owner userdata.
 namespace fs=std::filesystem;auto fixture=fs::current_path()/L"fixture profiles \u03a9";
 {SavedPanel original;const auto bytes=encode(original);SavedPanel n;CHECK(decode(bytes,n));CHECK(encode(n)==bytes);
  for(const auto& bad:{std::string("B3VR-MENU-PANEL 2\n"),bytes+"junk",bytes.substr(0,25),std::string(17000,'x')}){n=original;CHECK(!decode(bad,n));CHECK(encode(n)==bytes);}
  n.panel.width=.1;bool threw=false;try{encode(n);}catch(...){threw=true;}CHECK(threw);
 }
 {PanelStore store(fixture/L"valid");SavedPanel value;std::optional<std::string> known;std::string error;CHECK(store.load(value,known,error));CHECK(!known);CHECK(store.save(value,known,error));const auto first=*known;
  value.panel.width=1.8;CHECK(store.save(value,known,error));CHECK(*known!=first);unsigned backups=0;for(const auto& f:fs::directory_iterator(fixture/L"valid"))if(f.path().filename().wstring().find(L".backup-")!=std::wstring::npos){std::ifstream in(f.path(),std::ios::binary);const std::string b{std::istreambuf_iterator<char>(in),{}};CHECK(b==first);++backups;}CHECK(backups==1);
  SavedPanel loaded;std::optional<std::string> other;CHECK(store.load(loaded,other,error));CHECK(loaded.panel.width==1.8);CHECK(other==known);
  const auto stale=known;value.panel.width=2;CHECK(store.save(value,known,error));value.panel.width=1.1;other=stale;CHECK(!store.save(value,other,error));CHECK(error.find("externally")!=std::string::npos);CHECK(store.load(loaded,other,error));CHECK(loaded.panel.width==2);
 }
 {const auto root=fixture/L"future";fs::create_directories(root);const std::string bytes="B3VR-MENU-PANEL 99\nfuture data";{std::ofstream out(root/L"menu-panel-layout.txt",std::ios::binary);out<<bytes;}PanelStore store(root);SavedPanel v;const auto before=encode(v);std::optional<std::string> known;std::string error;CHECK(!store.load(v,known,error));CHECK(encode(v)==before);CHECK(!store.save(v,known,error));std::ifstream in(root/L"menu-panel-layout.txt",std::ios::binary);CHECK(std::string(std::istreambuf_iterator<char>(in),{})==bytes);}
 {const auto root=fixture/L"busy";fs::create_directories(root);const HANDLE lock=CreateFileW((root/L".menu-panel.lock").c_str(),GENERIC_READ|GENERIC_WRITE,0,nullptr,OPEN_ALWAYS,FILE_ATTRIBUTE_NORMAL,nullptr);CHECK(lock!=INVALID_HANDLE_VALUE);PanelStore store(root);SavedPanel v;std::optional<std::string> known;std::string error;CHECK(!store.save(v,known,error));CHECK(!known);CHECK(!fs::exists(root/L"menu-panel-layout.txt"));CloseHandle(lock);CHECK(store.save(v,known,error));}
 {bool threw=false;try{PanelStore bad("relative-profile");}catch(...){threw=true;}CHECK(threw);}
 {Panel p;auto q=.2;p.pose.orientation={0,std::sin(q),0,std::cos(q)};b3gfx::xr::PanelLayout layout;CHECK(placement(p,layout));CHECK(layout.free_pose);CHECK(std::abs(layout.aspect-p.aspect)<1e-6);CHECK(close_enough(layout.local_pose.position[2],-1.8f));CHECK(std::abs(layout.local_pose.orientation[1]-std::sin(q))<1e-6);}

 // Feedback intent is bounded, one-shot per frame/hand, and quiet when unqualified.
 {b3feedback::Gate gate;b3feedback::Context c;c.frame=1;c.epoch=2;c.now=1;c.focused=c.paused=c.menu=c.session=c.bound=true;c.tracked={true,true};b3feedback::Request req{1,2,0,.3,25};auto pulse=gate.qualify(c,req,true);CHECK(pulse.ready);CHECK(pulse.duration_ns==25000000);CHECK(!gate.qualify(c,req,true).ready);req.hand=1;CHECK(gate.qualify(c,req,true).ready);c.frame=req.frame=2;c.now=1.01;CHECK(!gate.qualify(c,req,true).ready);req.amplitude=.5;CHECK(gate.qualify(c,req,true).ready);c.now=.5;c.frame=req.frame=3;CHECK(!gate.qualify(c,req,true).ready);}
 for(int fault=0;fault<15;fault++){b3feedback::Gate gate;b3feedback::Context c;c.frame=1;c.epoch=2;c.now=1;c.focused=c.paused=c.menu=c.session=c.bound=true;c.tracked={true,true};b3feedback::Request req{1,2,0,.3,25};bool enabled=true;
  if(fault==0)c.focused=false;if(fault==1)c.paused=false;if(fault==2)c.menu=false;if(fault==3)c.session=false;if(fault==4)c.bound=false;if(fault==5)c.tracked[0]=false;if(fault==6)req.frame=2;if(fault==7)req.epoch=3;if(fault==8)req.hand=2;if(fault==9)req.amplitude=0;if(fault==10)req.amplitude=1.1;if(fault==11)req.duration_ms=81;if(fault==12)req.duration_ms=4;if(fault==13)req.amplitude=std::numeric_limits<double>::quiet_NaN();if(fault==14)enabled=false;CHECK(!gate.qualify(c,req,enabled).ready);
 }
 // Atomic two-eye lifetime: pin failure unwinds prior pins, no partial eye commits.
 for(int fail=0;fail<10;fail++){int calls=0,pins=0;PairRetention owner([&](const Image&){if(calls++==fail)return false;++pins;return true;},[&](const Image&){--pins;});auto p=pair();CHECK(!owner.begin(p));CHECK(pins==0);CHECK(!owner.busy());}
 {int n=0,pins=0;PairRetention owner([&](const Image&){if(n++==3)throw std::runtime_error("fake pin fault");++pins;return true;},[&](const Image&){--pins;});CHECK(!owner.begin(pair()));CHECK(!owner.busy());CHECK(pins==0);}
 {int pins=0;PairRetention owner([&](const Image&){++pins;return true;},[&](const Image&){--pins;});auto p=pair();p.external_scope_qualified=p.vendor_qualified=false;CHECK(owner.begin(p));CHECK(owner.retained()==10&&pins==10);CHECK(!owner.start_recording(1,1,7,false));CHECK(owner.cancel(0,false));CHECK(pins==0);}
 {int pins=0;PairRetention owner([&](const Image&){++pins;return true;},[&](const Image&){--pins;});CHECK(owner.begin(pair()));CHECK(!owner.begin(pair()));CHECK(owner.start_recording(1,1,7,true));CHECK(!owner.submit(7,false,true));CHECK(!owner.submit(7,true,false));CHECK(!owner.cancel(7,false));CHECK(owner.submit(7,true,true));CHECK(!owner.cancel(7,true));CHECK(!owner.complete(1,2,7,true));CHECK(!owner.complete(1,1,8,true));CHECK(!owner.complete(1,1,7,false));CHECK(owner.busy()&&pins==10);CHECK(owner.complete(1,1,7,true));CHECK(!owner.busy()&&pins==0);}
 {int pins=0;bool fail=true;PairRetention owner([&](const Image&){++pins;return true;},[&](const Image&){if(fail){fail=false;throw std::runtime_error("fake release fault");}--pins;});CHECK(owner.begin(pair()));CHECK(owner.start_recording(1,1,7,true));CHECK(owner.submit(7,true,true));CHECK(!owner.complete(1,1,7,true));CHECK(owner.busy()&&owner.retained()==10&&pins==10);CHECK(owner.complete(1,1,7,true));CHECK(pins==0);}

 // Cached native font image equals a fresh rebuild after row/highlight/status edits.
 {PaintModel m;m.width=480;m.height=360;m.layout={20,0,12,1};m.rows.assign(20,"STEERING GAIN 150%");m.title="BURNOUT VR / CONTROLS";m.status="SAVED";m.selected=0;Raster cache;CHECK(cache.update(m));const auto revision=cache.revision();const auto original=cache.pixels();CHECK(original.size()==480u*360*4);CHECK(!cache.update(m));CHECK(cache.painted_tiles()==0);CHECK(cache.revision()==revision);
  const auto timing_start=std::chrono::steady_clock::now();for(int k=0;k<1000;k++)cache.update(m);const auto static_us=std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-timing_start).count()/1000.;CHECK(cache.painted_tiles()==0);std::printf("BENCH CPU-only 480x360 warm unchanged menu: %.3f us/update over 1000 iterations; no GPU/FPS inference\n",static_us);
  m.rows[3]="GAIN 175%";CHECK(cache.update(m));CHECK(cache.painted_tiles()==1);Raster fresh;CHECK(fresh.update(m));CHECK(cache.pixels()==fresh.pixels());m.selected=3;CHECK(cache.update(m));CHECK(cache.painted_tiles()==2);Raster selected;selected.update(m);CHECK(cache.pixels()==selected.pixels());m.status="SAVE FAILED / DRAFT KEPT";CHECK(cache.update(m));CHECK(cache.painted_tiles()==1);
  const auto saved=cache.pixels();auto bad=m;bad.layout.rows++;CHECK(!Raster::valid(bad));CHECK(!cache.update(bad));CHECK(cache.pixels()==saved);m.layout.first=8;CHECK(cache.update(m));Raster scrolled;scrolled.update(m);CHECK(cache.pixels()==scrolled.pixels());
  // CPU-only portable image preview, not a screenshot or acceptance evidence.
  std::ofstream out("menu-layout-preview.ppm",std::ios::binary);out<<"P6\n"<<cache.width()<<' '<<cache.height()<<"\n255\n";for(std::size_t i=0;i<cache.pixels().size();i+=4)out.write(reinterpret_cast<const char*>(cache.pixels().data()+i),3);CHECK(bool(out));
 }
 {InputRoute router;RouteInput in;in.visible=in.paused=in.focused=true;in.frame=in.pointer_frame=1;in.epoch=in.pointer_epoch=1;router.choose(in);in.frame=in.pointer_frame=2;router.choose(in);
  in.pointer.action=Action::Choose;in.pointer.row=0;in.index_events=xrinput::Confirm;auto routed=router.choose(in);CHECK(routed.source==Source::Pointer);CHECK(routed.events==xrinput::Confirm);xrmenu::Menu menu;auto result=dispatch(menu,routed);CHECK(result.before==xrmenu::Page::Home);CHECK(result.action==xrmenu::Action::None);CHECK(result.after==xrmenu::Page::Camera);CHECK(router.choose(in).events==0);
  in.pointer={};in.frame=in.pointer_frame=3;CHECK(router.choose(in).events==0);in.index_events=0;router.choose(in);in.index_events=xrinput::Down;CHECK(router.choose(in).source==Source::Index);
  in.frame=in.pointer_frame=4;in.native_events=xrinput::Back;in.pointer.action=Action::Choose;CHECK(router.choose(in).source==Source::Native);in.frame=in.pointer_frame=5;in.native_events=0;in.pointer_epoch=2;in.index_events=0;CHECK(router.choose(in).events==0);
  in.pointer_epoch=1;in.pointer.action=Action::None;in.pointer.released=true;in.index_events=xrinput::Back;CHECK(router.choose(in).events==0);
 }
 {InputRoute router;RouteInput in;in.visible=in.paused=in.focused=true;in.frame=in.pointer_frame=1;in.epoch=in.pointer_epoch=1;router.choose(in);in.frame=in.pointer_frame=2;in.pointer.hand=0;in.pointer.hover=3;in.pointer.pointers[0].u=.5;in.pointer.pointers[0].v=.4;in.native_events=xrinput::Down;CHECK(router.choose(in).source==Source::Native);in.native_events=0;CHECK(router.choose(in).row==-1);in.frame=in.pointer_frame=3;in.pointer.pointers[0].u=.52;CHECK(router.choose(in).row==3);in.focused=false;in.pointer.action=Action::Choose;CHECK(router.choose(in).events==0);}
 {Rig r;r.in.hands[0].grip=true;r.step();r.in.hands[0].grip_pose.position.x=.25;r.step();InputRoute route;RouteInput in;in.visible=in.paused=in.focused=true;in.frame=1;in.epoch=1;route.choose(in);in.frame=2;in.dragging=true;in.native_events=xrinput::Back;auto choice=route.choose(in);CHECK(choice.cancel_drag);xrmenu::Menu m;m.page=xrmenu::Page::Camera;auto result=dispatch(m,choice);CHECK(result.cancel_drag);CHECK(m.page==xrmenu::Page::Camera);CHECK(r.menu.cancel_drag(r.panel));CHECK(close_enough(r.panel.pose.position.x,0));}
 for(int i=-8;i<=8;i++){const double yaw=i*.15;Pose head{{i*.1,1.6,.2},{0,std::sin(yaw*.5),0,std::cos(yaw*.5)}};SavedPanel saved;Panel local;CHECK(restore_local(saved,head,local));CHECK(std::abs(length(local.pose.position-head.position)-1.8)<1e-8);SavedPanel roundtrip;CHECK(capture_relative(local,head,{},roundtrip));CHECK(length(roundtrip.panel.pose.position-saved.panel.pose.position)<1e-8);CHECK(std::abs(roundtrip.panel.pose.orientation.w-1)<1e-8);}
 // Real History prepares/commits only through both-eye recording + whole-pair fence.
 {using b3temporal39::DeferredHistory;namespace t=b3gfx::xr::temporal;auto buffers=pair();t::Pair transforms;transforms.id=buffers.frame;transforms.epoch=buffers.epoch;transforms.context=buffers.context;transforms.time=1000000;for(auto& e:transforms.eyes){e.render={buffers.render_width,buffers.render_height};e.output={buffers.output_width,buffers.output_height};e.view_projection={1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1};}
  int pins=0;DeferredHistory h([&](const Image&){++pins;return true;},[&](const Image&){--pins;});CHECK(!h.prepare(buffers,transforms,t::All&~t::DenseMotion));CHECK(h.prepare(buffers,transforms,t::All));CHECK(h.reset_reasons()&t::First);CHECK(h.start(7,true));CHECK(h.eye(0));CHECK(!h.eye(0));CHECK(!h.submit(true));CHECK(h.eye(1));CHECK(!h.submit(false));CHECK(h.submit(true));CHECK(!h.abort(true));CHECK(!h.complete(1,1,7,false));CHECK(h.busy()&&pins==10);CHECK(h.complete(1,1,7,true));CHECK(!h.busy()&&pins==0);
  buffers.frame=++transforms.id;transforms.time+=16000000;for(auto& e:buffers.eyes)for(Image* img:{&e.color,&e.source_depth,&e.depth,&e.motion,&e.output})img->frame=buffers.frame;CHECK(h.prepare(buffers,transforms,t::All));CHECK(h.reset_reasons()==0);CHECK(h.start(8,true));CHECK(h.abort(true));CHECK(pins==0);buffers.frame=++transforms.id;transforms.time+=16000000;for(auto& e:buffers.eyes)for(Image* img:{&e.color,&e.source_depth,&e.depth,&e.motion,&e.output})img->frame=buffers.frame;CHECK(h.prepare(buffers,transforms,t::All));CHECK(h.reset_reasons()&t::Aborted);CHECK(h.abort(false));
 }

 {auto split=classify(xrinput::Confirm|xrinput::Down|xrinput::Open,xrinput::Down,xrinput::Confirm);CHECK(split.all==(xrinput::Confirm|xrinput::Down|xrinput::Open));CHECK(split.native==xrinput::Down);CHECK(split.index==xrinput::Confirm);split=classify(xrinput::Confirm,xrinput::Confirm,xrinput::Confirm);CHECK(split.native==xrinput::Confirm&&split.index==0);CHECK(classify(xrinput::Back,0,0).native==xrinput::Back);}
 {xrmenu::Menu m;CHECK(m.rows().size()==15);m.spatial_available=true;CHECK(m.rows().size()==16);m.selected=14;CHECK(m.input(xrinput::Confirm)==xrmenu::Action::None);CHECK(m.page==xrmenu::Page::SpatialMenu);CHECK(m.input(xrinput::Back)==xrmenu::Action::None);CHECK(m.page==xrmenu::Page::Home);m.spatial_available=false;m.selected=14;CHECK(m.input(xrinput::Confirm)==xrmenu::Action::Close);}
 auto frame=[](std::uint64_t id){b3gfx::xr::Frame f;f.id=id;f.focused=f.should_render=true;f.head.position[1]=1.6f;f.hands[0].active=f.hands[0].grip_tracked=true;f.hands[0].pose.position[1]=1.915f;f.hands[0].grip_pose.position[1]=1.3f;return f;};
 {const auto root=fixture/L"lifecycle";Lifecycle life(root);xrmenu::Menu m;m.spatial_available=true;auto f=frame(1);auto tick=life.frame(f,m,true,true,1,0,0);CHECK(tick.valid);CHECK(!fs::exists(root/L"menu-panel-layout.txt"));CHECK(!life.frame(f,m,true,true,1,0,0).valid);f=frame(2);life.frame(f,m,true,true,1.016,0,0);
  CHECK(life.adjust(8,xrinput::Confirm));CHECK(fs::exists(root/L"menu-panel-layout.txt"));CHECK(std::abs(life.panel().width-1.45)<1e-8);CHECK(!life.dirty());CHECK(life.adjust(4,xrinput::Confirm));CHECK(!life.options().haptics);f=frame(3);tick=life.frame(f,m,true,true,1.032,0,0);life.apply_feedback(f,tick,true);CHECK(!f.menu_feedback.enabled);CHECK(f.menu_feedback.epoch==tick.epoch);
  PanelStore other(root);SavedPanel value;std::optional<std::string> known;std::string why;CHECK(other.load(value,known,why));value.panel.width=1.9;CHECK(other.save(value,known,why));const auto external=*known;CHECK(!life.adjust(3,xrinput::Confirm));CHECK(life.dirty());CHECK(life.status().find("DRAFT RETAINED")!=std::string::npos);
  life.suspend();f=frame(4);tick=life.frame(f,m,true,true,1.048,0,0);CHECK(tick.valid);CHECK(life.dirty());CHECK(!life.options().laser);CHECK(life.adjust(1,xrinput::Confirm));CHECK(!life.dirty());CHECK(std::abs(life.panel().width-1.9)<1e-8);CHECK(life.options().laser);CHECK(other.load(value,known,why));CHECK(*known==external);
  f=frame(5);life.frame(f,m,true,true,1.064,0,0);f=frame(6);f.hands[0].grip=true;life.frame(f,m,true,true,1.080,0,0);f=frame(7);f.hands[0].grip=true;f.hands[0].grip_pose.position[0]=.3f;life.frame(f,m,true,true,1.096,0,0);CHECK(life.panel().pose.position.x>.2);f=frame(8);f.origin.position[0]=.2f;f.hands[0].grip=true;tick=life.frame(f,m,true,true,1.112,0,0);CHECK(tick.valid);CHECK(std::abs(life.panel().pose.position.x)<1e-8);CHECK(other.load(value,known,why));CHECK(*known==external);
  f=frame(9);f.focused=false;CHECK(!life.frame(f,m,true,true,1.128,xrinput::Confirm,0).valid);CHECK(!life.adjust(8,xrinput::Confirm));
 }
 {const auto root=fixture/L"future-lifecycle";fs::create_directories(root);const std::string bytes="B3VR-MENU-PANEL 99\nfuture";{std::ofstream out(root/L"menu-panel-layout.txt",std::ios::binary);out<<bytes;}Lifecycle life(root);xrmenu::Menu m;auto f=frame(1);CHECK(life.frame(f,m,true,true,1,0,0).valid);CHECK(!life.adjust(8,xrinput::Confirm));CHECK(life.dirty());std::ifstream input(root/L"menu-panel-layout.txt",std::ios::binary);CHECK(std::string(std::istreambuf_iterator<char>(input),{})==bytes);}

 {auto split=classify(xrinput::Back,0,xrinput::Y);CHECK(split.index==xrinput::Back&&split.native==0);split=classify(xrinput::Back,xrinput::Y,xrinput::Y);CHECK(split.native==xrinput::Back&&split.index==0);}
 {using b3temporal39::DeferredHistory;namespace t=b3gfx::xr::temporal;auto buffers=pair();t::Pair transforms;transforms.id=buffers.frame;transforms.epoch=buffers.epoch;transforms.context=buffers.context;transforms.time=1000000;for(auto& e:transforms.eyes){e.render={buffers.render_width,buffers.render_height};e.output={buffers.output_width,buffers.output_height};e.view_projection={1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1};}
  int pins=0;DeferredHistory h([&](const Image&){++pins;return true;},[&](const Image&){--pins;});CHECK(h.prepare(buffers,transforms,t::All));CHECK(h.start(7,true));CHECK(h.eye(0));CHECK(h.eye(1));CHECK(h.submit(true));h.invalidate_history();CHECK(h.busy()&&pins==10);CHECK(!h.complete(1,1,7,false));CHECK(h.complete(1,1,7,true));CHECK(!h.history_committed());CHECK(!h.busy()&&pins==0);
  buffers.frame=++transforms.id;transforms.time+=16000000;for(auto& e:buffers.eyes)for(Image* img:{&e.color,&e.source_depth,&e.depth,&e.motion,&e.output})img->frame=buffers.frame;CHECK(h.prepare(buffers,transforms,t::All));CHECK(h.reset_reasons()&t::Context);CHECK(h.abort(false));
 }
 std::printf("PASS %u P40 current-frame menu/lifecycle/source routing checks; no GPU, runtime or hardware calls\n",checks);
}
