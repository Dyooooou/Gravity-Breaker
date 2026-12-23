#include "numeric.h"
#include <assert.h>
#include <stdio.h>
int main(void){
    Field f={.count=1,.radius=180,.k=16};
    Motion start={{50,0},{0,0}};
    Motion e=integrate(start,f,.1f,false),r=integrate(start,f,.1f,true);
    printf("Euler: x %.6f v %.6f, RK4: x %.6f ref %.6f\n",e.p.x,e.v.x,r.p.x,50*cos(.4));
    assert(fabs(e.p.x-50)<.001&&fabs(e.v.x+80)<.001&&fabs(r.p.x-50*cos(.4))<.001);
    for(int n=2;n<=4;n+=2){
        double a=energy(2,n,false),b=energy(2,n,true);
        double err=fabs(trial(n*30,false).p.x-50*cos(4));
        printf("n=%d trapezoid %.4f, Simpson %.4f, damage %.2f/%.2f, Euler steps %d x=%.6f err %.6f\n",n,a,b,3*a,3*b,n*30,trial(n*30,false).p.x,err);
        assert(fabs(a-(n==2?34:32.5))<.001&&fabs(b-32)<.001);
        assert(fabs(trial(n*30,true).p.x-50*cos(4))<.001);
    }
    assert(fabs(trial(120,false).p.x-50*cos(4))<fabs(trial(60,false).p.x-50*cos(4)));
    assert(energy(0,4,true)==0&&energy(1,4,true)==10);
    assert(pull(vec(190,0),f).x==0);
    puts("Numerical tests passed");
}
