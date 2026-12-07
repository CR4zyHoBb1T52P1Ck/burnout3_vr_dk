// SPDX-License-Identifier: MIT
using System;using System.IO;using System.Drawing;using System.Drawing.Drawing2D;using System.Windows.Forms;
namespace Burnout3VR {
// Original procedural artwork. No retail art or reference-project assets are bundled.
sealed class RacingSurface:Panel {
 Image art;bool show=true;int dim=65;
 public RacingSurface(){DoubleBuffered=true;ResizeRedraw=true;BackColor=Color.FromArgb(15,20,28);}
 public void Configure(Setup s){show=s.backgroundVisible;dim=Math.Max(0,Math.Min(90,s.backgroundDim));if(art!=null){art.Dispose();art=null;}try{if(!String.IsNullOrEmpty(s.background)&&System.Text.RegularExpressions.Regex.IsMatch(s.background,@"\Auserdata/appearance/background-[a-f0-9]{12}\.(jpg|png)\z")){string path=Path.Combine(Model.Root,s.background.Replace('/',Path.DirectorySeparatorChar));if(new FileInfo(path).Length<=20L*1024*1024)using(var source=Image.FromFile(path)){if(source.Width<=8192&&source.Height<=8192)art=new Bitmap(source);}}}catch{}Invalidate();}
 protected override void OnPaintBackground(PaintEventArgs e){base.OnPaintBackground(e);if(!show)return;var g=e.Graphics;g.SmoothingMode=SmoothingMode.AntiAlias;int w=Width,h=Height;if(w<1||h<1)return;
  if(art!=null){float ratio=Math.Max(w/(float)art.Width,h/(float)art.Height);float aw=art.Width*ratio,ah=art.Height*ratio;g.DrawImage(art,(w-aw)/2,(h-ah)/2,aw,ah);}else{
   using(var sky=new LinearGradientBrush(new Point(0,0),new Point(0,h),Color.FromArgb(28,73,106),Color.FromArgb(6,10,22)))g.FillRectangle(sky,ClientRectangle);
   using(var city=new SolidBrush(Color.FromArgb(20,30,47)))for(int i=0;i<28;i++){int bh=22+(i*47%119),x=i*w/27;g.FillRectangle(city,x,h/3-bh,w/40+5,bh);}
   using(var road=new SolidBrush(Color.FromArgb(18,25,38)))g.FillPolygon(road,new[]{new Point(w/2-12,h/3),new Point(w/2+12,h/3),new Point(w,h),new Point(0,h)});
   using(var edge=new Pen(Color.FromArgb(75,180,235),3)){g.DrawLine(edge,w/2-14,h/3,0,h);g.DrawLine(edge,w/2+14,h/3,w,h);}
   using(var lane=new Pen(Color.FromArgb(155,204,224),2))for(int i=1;i<9;i++){float t=i/9f,t2=Math.Min(1,t+.025f+t*.035f);g.DrawLine(lane,w/2,h/3+(h-h/3)*t*t,w/2,h/3+(h-h/3)*t2*t2);}
   using(var streak=new Pen(Color.FromArgb(100,255,188,75),2))for(int i=0;i<9;i++)g.DrawLine(streak,w*.70f+i*16,h*.18f+i*8,w*.91f+i*16,h*.08f+i*8);
  }
  using(var shade=new SolidBrush(Color.FromArgb(dim*255/100,0,0,0)))g.FillRectangle(shade,ClientRectangle);
 }
 protected override void Dispose(bool disposing){if(disposing&&art!=null)art.Dispose();base.Dispose(disposing);}
}
}
