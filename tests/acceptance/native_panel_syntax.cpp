#include "menu/native_panel.h"
void probe(b3gfx::Device& d,const b3menu::PaintModel& m,const std::array<b3menu::Pointer,2>& p,std::vector<b3gfx::DrawItem>& out){b3menu::NativePanel panel;panel.draw_list(d,m,p,out);}
