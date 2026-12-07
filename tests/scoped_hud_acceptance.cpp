#include "xr_hud.h"
#include "xr_mod_menu.h"
#include <functional>
#include <iostream>
using namespace b3replay;
int cases=0,checks=0,failed=0;void check(bool b){++checks;if(!b)throw std::runtime_error("check "+std::to_string(checks));}void run(const char*n,const std::function<void()>&f){++cases;try{f();}catch(const std::exception&e){++failed;std::cerr<<n<<": "<<e.what()<<"\n";}}
void allow(const std::filesystem::path& p){
#ifdef _WIN32
_wputenv_s(L"B3_XR_HUD_LAYOUTS",p.c_str());
#else
setenv("B3_XR_HUD_LAYOUTS",p.c_str(),1);
#endif
}
int main(){
 run("HUD event keys are deterministic without addresses or session counters",[]{auto a=xrhudscope::race_key("us\\c1_v1",0x123456789ULL,0x551234,1,false);check(!a.empty());check(a==xrhudscope::race_key("US/C1_V1",0x123456789ULL,0x551234,1,false));check(a!=xrhudscope::race_key("US/C1_V1",0x123456788ULL,0x551234,1,false));check(a!=xrhudscope::race_key("US/C1_V1",0x123456789ULL,0x551235,1,false));check(a!=xrhudscope::race_key("US/C1_V1",0x123456789ULL,0x551234,1,true));check(a!=xrhudscope::race_key("US/C1_V1",0x123456789ULL,0x551234,2,false));check(xrhudscope::race_key("",123,1,0,false).empty());check(xrhudscope::race_key("US/C1_V1",0,1,0,false).empty());check(!xrhudscope::car("COMP/CAR.BGV"));});
 run("HUD car/race sidecars inherit old edits and isolate each camera and event",[]{
  auto dir=std::filesystem::current_path()/("scoped-hud-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));auto file=dir/"hud-layouts.txt";allow(file);xrhud::Editor old;old.context(21);xrhud::Widget w;w.local[12]=.25f;w.label=2;w.attach=1;w.locked=true;old.layouts[{21,42}]=w;old.layouts[{20,42}]=w;check(old.save(file));const auto legacy=xrhud::Editor::file_text(file);
  const auto race1=xrhudscope::race_key("US/C1_V1",11,22,1,false),race2=xrhudscope::race_key("US/C1_V1",12,22,1,false);const std::string car1="COMP/CAR1.BGV",car2="COMP/CAR2.BGV";
  xrhud::Editor e;check(e.load(file));check(e.context_scoped(21,car1,race1,3,file));check(e.layouts.at({21,42}).local[12]==.25f);e.begin_draft();e.layouts.at({21,42}).local[12]=.75f;e.dirty=true;
  check(e.context_scoped(21,car1,race2,3,file));check(!e.dirty&&!e.draft&&e.layouts.at({21,42}).local[12]==.25f);check(xrhud::Editor::file_text(file)==legacy);check(e.context_scoped(21,car1,race1,3,file));check(e.layouts.at({21,42}).local[12]==.75f);check(e.layouts.at({20,42}).local[12]==.25f);
  check(e.context_scoped(21,car2,race1,3,file));check(e.layouts.at({21,42}).local[12]==.25f);check(e.context_scoped(21,car1,race1,1,file));e.layouts.at({21,42}).local[12]=.5f;check(e.save(file));e.accept_draft();
  check(e.context_scoped(21,car2,race1,2,file));e.layouts.at({21,42}).local[12]=.4f;check(e.save(file));e.accept_draft();
  xrhud::Editor restarted;check(restarted.load(file));check(restarted.context_scoped(21,car1,race1,3,file));check(restarted.layouts.at({21,42}).local[12]==.75f);check(restarted.context_scoped(21,car1,race2,3,file));check(restarted.layouts.at({21,42}).local[12]==.5f);check(restarted.context_scoped(21,car2,race1,3,file));check(restarted.layouts.at({21,42}).local[12]==.4f);check(restarted.context_scoped(21,car2,race2,3,file));check(restarted.layouts.at({21,42}).local[12]==.25f);check(xrhud::Editor::file_text(file)==legacy);
 });
 run("HUD sidecar-only profiles roundtrip and fail safely on external edits",[]{auto dir=std::filesystem::current_path()/("scoped-only-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));auto file=dir/"hud-layouts.txt";allow(file);auto side=xrhud::Editor::scoped_path(file);xrhud::Editor e;check(e.context_scoped(21,"COMP/CAR1.BGV","R1/US/C1|S:1",3,file));e.layouts[{21,9}]={};e.layouts[{21,9}].local[14]=-1;check(e.save(file));check(!std::filesystem::exists(file));xrhud::Editor n;check(n.load(file));check(n.context_scoped(21,"COMP/CAR1.BGV","R1/US/C1|S:1",3,file));check(n.layouts.at({21,9}).local[14]==-1);auto original=xrhud::Editor::file_text(side);{std::ofstream out(side,std::ios::binary);out<<"UNKNOWN FUTURE FORMAT\n";}n.begin_draft();n.layouts.at({21,9}).local[14]=-2;n.dirty=true;check(!n.context_scoped(21,"COMP/CAR2.BGV","R1/US/C1|S:1",3,file));check(n.scope_car=="COMP/CAR1.BGV"&&n.dirty&&n.draft);check(xrhud::Editor::file_text(side)=="UNKNOWN FUTURE FORMAT\n");xrhud::Editor broken;check(!broken.load(file)&&!broken.scoped_valid);check(broken.context_scoped(21,"COMP/CAR1.BGV","R1/US/C1|S:1",3,file));check(!broken.save(file));check(xrhud::Editor::file_text(side)=="UNKNOWN FUTURE FORMAT\n");std::istringstream dup(original+original.substr(original.find('\n')+1));xrhud::Editor::ScopedMap map;check(!xrhud::Editor::read_scoped(dup,map));});
 run("HUD invalid race identity refuses saves and settings expose all four scopes",[]{xrhud::Editor e;auto file=std::filesystem::current_path()/"unknown-race/hud-layouts.txt";allow(file);check(e.context_scoped(21,"COMP/CAR1.BGV","",3,file));e.layouts[{21,9}]={};check(!e.scope_ready()&&!e.save(file));check(!std::filesystem::exists(file.parent_path()));xrmenu::Menu m;check(m.values.hud_scope==3);m.page=xrmenu::Page::Hud;m.selected=12;check(m.input(xrinput::Right)==xrmenu::Action::Changed&&m.values.hud_scope==0);m.values.hud_scope=4;check(!m.values.valid());});

 run("HUD truncated quoted identities cannot masquerade as an empty file",[]{for(const std::string& suffix:{"\"", "\"COMP/CAR1.BGV", "\"COMP/CAR1.BGV\"", "\"COMP/CAR1.BGV\" \"R1/US/C1"}){std::istringstream in("B3VRHUDSCOPES 1\n"+suffix);xrhud::Editor::ScopedMap map;check(!xrhud::Editor::read_scoped(in,map));}});
std::cout<<cases<<" cases / "<<checks<<" checks / "<<failed<<" failures\n";return failed?1:0;}
