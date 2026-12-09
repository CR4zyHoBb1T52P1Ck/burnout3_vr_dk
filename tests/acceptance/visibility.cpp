// SPDX-License-Identifier: MIT
#include "xr_results_panel.h"
#include "xr_presentation.h"
#include "xr_mod_menu.h"
#include <cstdio>
#include <cstdlib>
#include <limits>
unsigned checks=0;
#define CHECK(x) do{++checks;if(!(x)){std::fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x);std::exit(1);}}while(0)
bool near(float a,float b,float eps=.002f){return std::abs(a-b)<eps;}
int main(int argc,char**argv){
 using namespace b3replay;using namespace xrhud;
 // Actual release-host score capture: no optional replay hook needed.
 for(bool valid:{false,true})for(int state:{-1,0,1,2,3})for(int finish=0;finish<=5;finish++)for(unsigned replay=0;replay<=2;replay++)for(bool menu:{false,true})for(bool edit:{false,true}){
  Tick t;t.score.valid=valid;t.score.state=state;t.score.finish=finish;t.replay=replay;
  const bool expected=!menu&&!edit&&replay!=2&&(replay==1||(valid&&state==3&&finish>=1&&finish<=4));CHECK(xrresults::active(t,menu,edit)==expected);CHECK(!xrresults::active(t,menu,edit,true));
 }
 {Tick t;t.score={};t.score.valid=true;t.score.state=3;t.score.finish=1;CHECK(xrresults::active(t,false,false));t.score.state=0;CHECK(!xrresults::active(t,false,false));t.score.state=2;t.score.finish=0;CHECK(!xrresults::active(t,false,false));t.score.valid=false;CHECK(!xrresults::active(t,false,false));}
 // Entire result panel is forced visible even when gameplay HUD is hidden.
 {b3gfx::xr::Pose head;head.position[0]=2;head.position[1]=1.7f;b3gfx::xr::PanelLayout panel;panel.visible=false;CHECK(xrresults::place(head,9.f/16,2.25f,panel));CHECK(panel.visible&&panel.free_pose&&panel.valid());CHECK(near(panel.local_pose.position[0],2)&&near(panel.local_pose.position[1],1.7f)&&near(panel.local_pose.position[2],-2.25f));}
 // Mirror moves through a complete race: world position is not a local editor limit.
 for(float units:{.01f,.1f,1.f,3.f,10.f})for(float distance:{0.f,15.f,100.f,1000.f,10000.f})for(float angle:{0.f,.5f,1.5f}){
  Mat34 car{};car.r[0][0]=std::cos(angle);car.r[0][2]=-std::sin(angle);car.r[1][1]=1;car.r[2][0]=std::sin(angle);car.r[2][2]=std::cos(angle);car.r[3][0]=distance;car.r[3][1]=20;car.r[3][2]=-distance*.3f;
  auto world=xrpresentation::rear_panel(car,units,-.03f,.94f,.49f,.37f,.10f);M anchor= xrhud::anchor(car);for(int col=0;col<3;col++)for(int row=0;row<3;row++)anchor[col*4+row]*=units;
  std::array<M,2> anchors{anchor,anchor};Editor editor;editor.profile=21;editor.size=1.5f;editor.distance=1.5f;editor.height=.05f;editor.car_available=true;
  CHECK(world_affine(world));CHECK(editor.external(RearViewId,"REAR VIEW MIRROR",world,anchors,1));M output;CHECK(editor.external_model(RearViewId,anchors,output));for(int i=0;i<16;i++)CHECK(near(output[i],world[i],.006f));CHECK(editor.names.at(RearViewId)=="REAR VIEW MIRROR");
  // Registering the next world position does not overwrite the saved local adjustment.
  auto original=editor.layouts.at({21,RearViewId}).local;anchors[1][12]+=250;CHECK(editor.external(RearViewId,"REAR VIEW MIRROR",world,anchors,1));CHECK(editor.layouts.at({21,RearViewId}).local==original);CHECK(editor.external_model(RearViewId,anchors,output));CHECK(near(output[12],world[12]+250,.008f));
  editor.layouts.at({21,RearViewId}).visible=false;CHECK(!editor.external_model(RearViewId,anchors,output));
 }
 {M far=identity();far[12]=10000;CHECK(world_affine(far));CHECK(!valid(far));M bad=far;bad[0]=0;CHECK(!world_affine(bad));bad=far;bad[15]=0;CHECK(!world_affine(bad));bad=far;bad[12]=std::numeric_limits<float>::infinity();CHECK(!world_affine(bad));bad=far;bad[0]=-1;CHECK(!world_affine(bad));}
 CHECK(argc==2);const std::filesystem::path fixture=argv[1];
 {Editor editor;editor.profile=21;editor.size=1.5f;editor.car_available=true;auto mount=identity();mount[0]=.37f;mount[5]=.10f;mount[13]=.25f;mount[14]=-1.25f;
  Widget hud;hud.local=identity();hud.local[14]=-2;editor.layouts[{21,77}]=hud;CHECK(editor.recover_external(RearViewId,0,mount));CHECK(editor.layouts.at({21,77}).local==hud.local);CHECK(editor.layouts.at({21,RearViewId}).visible&&!editor.layouts.at({21,RearViewId}).locked);std::array<M,2> anchors{identity(),identity()};M placed;CHECK(editor.external_model(RearViewId,anchors,placed));CHECK(near(placed[0],.37f)&&near(placed[5],.10f)&&near(placed[13],.25f)&&near(placed[14],-1.25f));CHECK(editor.save(fixture));Editor restored;CHECK(restored.load(fixture));restored.profile=21;restored.size=editor.size;restored.distance=editor.distance;restored.height=editor.height;CHECK(restored.external_model(RearViewId,anchors,placed));CHECK(near(placed[14],-1.25f));}
 {xrmenu::Menu menu;menu.page=xrmenu::Page::Rear;CHECK(menu.rows().size()==16);menu.selected=13;CHECK(menu.input(xrinput::Confirm)==xrmenu::Action::SelectRear);menu.selected=14;CHECK(menu.input(xrinput::Confirm)==xrmenu::Action::RecoverRear);menu.selected=15;menu.input(xrinput::Confirm);CHECK(menu.page==xrmenu::Page::Home);}

 // Both result styles, before-cull near-car mount and actual per-eye projection.
 {
  Vehicle car;car.player=0;car.main.r[0][0]=car.main.r[1][1]=car.main.r[2][2]=1;car.main.r[3][0]=1000;car.main.r[3][2]=2000;
  Camera native;native.valid=true;native.m=car.main;native.m.r[3][0]=5000;xrcamera::Settings saved;const auto original_mode=saved.mode;Camera seat;
  CHECK(xrresults::near_car_camera(native,&car,saved,1,seat));CHECK(saved.mode==original_mode);CHECK(native.m.r[3][0]==5000);CHECK(std::abs(seat.m.r[3][0]-car.main.r[3][0])<5);CHECK(!xrresults::near_car_camera(native,nullptr,saved,1,seat));CHECK(xrresults::near_car_camera(native,&car,saved,1,seat));
  stereo::Request request;request.units_per_metre=1;request.near_metres=.1f;for(int i=0;i<2;i++){request.eyes[i].pose.position[0]=i?.032f:-.032f;request.eyes[i].fov={-.7f,.7f,.7f,-.7f};}stereo::Rig rig;CHECK(stereo::make_rig(seat,request,rig));
  std::array<M,2> views{rig.eyes[0].view_proj,rig.eyes[1].view_proj};b3gfx::DrawItem item;item.overlay=true;item.scissor[2]=.5f;item.scissor[3]=.5f;auto identity_model=xrhud::identity();std::copy(identity_model.begin(),identity_model.end(),item.model);std::vector<b3gfx::DrawItem> source{item};std::array<std::vector<b3gfx::DrawItem>,2> out;
  CHECK(xrresults::car_panel(seat,1,2.5f,.75f,2.75f,views,source,out));CHECK(out[0].size()==1&&out[1].size()==1);CHECK(out[0][0].overlay&&out[1][0].overlay);CHECK(out[0][0].scissor[2]==0&&source[0].scissor[2]==.5f);CHECK(!out[0][0].overlay_ztest&&!out[1][0].overlay_zwrite);
  const float lx=out[0][0].model[12]/out[0][0].model[15],rx=out[1][0].model[12]/out[1][0].model[15];CHECK(std::isfinite(lx)&&std::isfinite(rx)&&std::abs(lx)<1&&std::abs(rx)<1);CHECK(std::abs(lx-rx)>.001f);
  auto previous=out[0][0].model[12];auto bad=views;bad[1][3]=std::numeric_limits<float>::quiet_NaN();CHECK(!xrresults::car_panel(seat,1,2.5f,.75f,2.75f,bad,source,out));CHECK(out[0][0].model[12]==previous);CHECK(!xrresults::car_panel(seat,1,.5f,.75f,2.75f,views,source,out));
  source[0].overlay=false;CHECK(!xrresults::car_panel(seat,1,2.5f,.75f,2.75f,views,source,out));
 }
 {
  auto directory=fixture.parent_path()/"results-options-profile";std::filesystem::create_directories(directory);xrmenu::Settings settings;CHECK(settings.results_mode==0);settings.results_mode=1;settings.results_distance_cm=275;settings.results_width_cm=250;std::string error;CHECK(xrmenu::save(directory,settings,error));xrmenu::Settings loaded;if(!xrmenu::load(directory/"vr-settings.ini",loaded,error)){std::fprintf(stderr,"LOAD ERROR: %s\n",error.c_str());CHECK(false);}CHECK(loaded.results_mode==1&&loaded.results_distance_cm==275&&loaded.results_width_cm==250);
  std::ifstream stream(directory/"vr-settings.ini");std::string line;std::getline(stream,line);CHECK(line=="version 15");
  auto legacy=fixture.parent_path()/"legacy-v14";std::filesystem::create_directories(legacy);{std::ofstream f(legacy/"vr-settings.ini");f<<"version 14\nrear_width_cm 37\n";}xrmenu::Settings inherited;CHECK(xrmenu::load(legacy/"vr-settings.ini",inherited,error));CHECK(inherited.results_mode==0&&inherited.rear_width_cm==37);CHECK(inherited.results_distance_cm==225&&inherited.results_width_cm==300);
  auto invalid=loaded;invalid.results_mode=2;CHECK(!invalid.valid());invalid=loaded;invalid.results_width_cm=74;CHECK(!invalid.valid());invalid=loaded;invalid.results_distance_cm=149;CHECK(!invalid.valid());
  xrmenu::Menu menu;menu.page=xrmenu::Page::RacePanels;CHECK(menu.rows().size()==10);menu.selected=5;CHECK(menu.input(xrinput::Confirm)==xrmenu::Action::Changed);CHECK(menu.values.results_mode==1);menu.input(xrinput::Confirm);CHECK(menu.values.results_mode==0);menu.selected=6;menu.input(xrinput::Right);CHECK(menu.values.results_distance_cm==230);menu.selected=7;menu.input(xrinput::Left);CHECK(menu.values.results_width_cm==295);menu.selected=9;menu.input(xrinput::Confirm);CHECK(menu.page!=xrmenu::Page::RacePanels);
 }
 std::printf("PASS %u result-completion/moving-world mirror/recovery/save/menu CPU checks; no SDL/runtime/device calls\n",checks);
}
