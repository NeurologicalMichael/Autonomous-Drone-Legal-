/* GPL-3.0-or-later harness. Calculation library is unmodified KiCad 10.0 source
 * (GPL-2.0-or-later). Nominal model only; vendor stack and solder mask differ. */
#include <iostream>
#include <transline_calculations/coupled_microstrip.h>
double impedance(double h)
{
    using P=TRANSLINE_PARAMETERS;
    COUPLED_MICROSTRIP c;
    c.SetParameter(P::EPSILONR,4.5);
    c.SetParameter(P::H,h*1e-3);
    c.SetParameter(P::T,0.035e-3);
    c.SetParameter(P::PHYS_WIDTH,0.18e-3);
    c.SetParameter(P::PHYS_S,0.10e-3);
    c.SetParameter(P::PHYS_LEN,0.034);
    c.SetParameter(P::H_T,1e20);
    c.SetParameter(P::FREQUENCY,12e6);
    c.SetParameter(P::MURC,1);
    c.SetParameter(P::SIGMA,5.8e7);
    c.SetParameter(P::TAND,.02);
    c.SetParameter(P::ROUGH,0);
    c.Analyse();
    return c.GetAnalysisResults().at(P::Z_DIFF).first;
}
int main() {
    std::cout<<"{\"model\":\"Unmodified KiCad 10.0 coupled microstrip; bare copper, no soldermask or coplanar copper model\",\"samples\":[";
    bool first=true;
    for(double h : {.10,.12,.15,.18,.21,.25}) {
        if(!first)std::cout<<",";first=false;
        std::cout<<"{\"reference_distance_mm\":"<<h<<",\"differential_ohms\":"<<impedance(h)<<"}";
    }
    double lo=.10,hi=.25;
    for(int i=0;i<50;i++) { double mid=(lo+hi)/2;if(impedance(mid)<90)lo=mid;else hi=mid; }
    std::cout<<"],\"bare_model_90ohm_height_mm\":"<<(lo+hi)/2<<"}\n";
}
