// Bake quarter-steps from a 768x384 RGBA sheet. 8 columns, four independent loops.
// Symmetric block search on premultiplied colours, bilinear vector interpolation.
#include <cstdio>
#include <cmath>
#include <algorithm>
using namespace std;
constexpr int N=96, W=N*8, H=N*4, S=6;
struct Pixel{unsigned char c[4];};
struct V{float x,y;};
Pixel src[H][W],dst[H*3][W];
using Flow=V[N/S+1][N/S+1];
Pixel at(int k,int x,int y){
 if(x<0||y<0||x>=N||y>=N)return {};
 return src[k/8*N+y][k%8*N+x];
}
void solve(int a,int b,Flow &f){
 for(int i=0;i<=N;i+=S)for(int j=0;j<=N;j+=S){
 int best=1e9;
 for(int u=-10;u<=10;u++)for(int v=-10;v<=10;v++){
 int cost=(u*u+v*v)*9;
 for(int y=i-5;y<=i+5&&cost<best;y+=2)for(int x=j-5;x<=j+5;x+=2){
 auto p=at(a,x,y),q=at(b,x+u,y+v);
 cost+=abs(p.c[3]-q.c[3])+abs(p.c[1]*p.c[3]-q.c[1]*q.c[3])/255;
 }
 if(cost<best){best=cost;f[i/S][j/S]={float(u),float(v)};}
 }
 }
}
void add(int a,Flow &f,int x,int y,float t,float *rgba){
 float xx=x,yy=y;
 for(int i=0;i<2;i++)for(int j=0;j<2;j++){
 auto d=f[y/S+i][x/S+j];float w=t*(i?y%S:S-y%S)*(j?x%S:S-x%S)/(S*S);
 xx-=d.x*w;yy-=d.y*w;
 }
 int u=floor(xx),v=floor(yy);
 for(int i=0;i<2;i++)for(int j=0;j<2;j++){
 auto p=at(a,u+j,v+i);float w=(1-t)*(1-abs(yy-v-i))*(1-abs(xx-u-j))*p.c[3];
 rgba[3]+=w;for(int z=0;z<3;z++)rgba[z]+=p.c[z]*w;
 }
}
int main(){
 if(fread(src,1,sizeof src,stdin)!=sizeof src)return 1;
 for(int a=0;a<32;a++){
 int b=a/8*8+(a+1)%8;Flow l,r;solve(a,b,l);solve(b,a,r);
 for(int h=0;h<3;h++)for(int y=0;y<N;y++)for(int x=0;x<N;x++){
 float val[4]={},t=(h+1)*.25f;add(a,l,x,y,t,val);add(b,r,x,y,1-t,val);
 auto &p=dst[h*H+a/8*N+y][a%8*N+x];
 for(int z=0;z<4;z++)p.c[z]=clamp(int(round(z==3?val[z]:val[z]/max(.001f,val[3]))),0,255);
 }
 }
 return fwrite(dst,1,sizeof dst,stdout)!=sizeof dst;
}
