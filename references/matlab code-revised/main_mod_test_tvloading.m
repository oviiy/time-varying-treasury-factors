clear
clc

%****************************************************
% This is the main function for the paper
% A Nonparametric Test for Structural Changes in Factor Models 
% Written by Xia WANG, Dec. 17, 2014, @SMU, Singapore
% get the result of simulation without bootstrap 
% Written by Xia WANG 
% Sep. 2014 @ Singapore 
%****************************************************
tic
N =200 ; 
T = 200 ; 
DGP =1; 
 h =  2.35 *  T^(-1/5)*N^(-1/10)*1.25^0; 
% h = 1/sqrt(12) *T^(-1/5); 
kern = 2; 
R = 2; 
if DGP == 5 
    R = 1; 
end 
tau = 0.15; 

Kmax = 6;    % upper bound of factors in BN criterion
 
rep =500  ;  % number of repetitions 
SM = ones(rep, 1);  % for statistics
SM1 = ones(rep, 1);  % for statistics
SM2 = ones(rep, 1);  % for statistics
SM3 = ones(rep, 1);  % for statistics
SM4 = ones(rep, 1);  % for statistics



HI_LM = ones(rep, 1);  % for statistics
HI_W = ones(rep, 1);  % for statistics

CDG_LM = ones(rep, 1);  % for statistics
CDG_W = ones(rep, 1);  % for statistics
 
BE_LM = ones(rep, N);  
randn('seed', 2015 );
rand('seed', 2015 );

% [ lam, sig ] = factor_loading( N, T, h, DGP); 
[ lam, sig ] = factor_loading_determine_factors( N, T, h, DGP);

lamT0 = zeros(N, rep);
lamTT = zeros(T, N, rep);
F0T = zeros(T, rep);
F2T = zeros(T, rep);
RP1 = zeros(rep,1); 
RP2 = zeros(rep,1); 
RI1 = zeros(rep,1); 
RI2 = zeros(rep,1); 

% [ data, F, lamtrue ] = DGP_test_tvloading(N, T, h, DGP, lam, sig );
 [ data, F, lamtrue ] = DGP_determine_factors(N, T, h, DGP, lam, sig );

m = mean(data)';         % dim: N x 1
s = std(data)';          % dim: N x 1
u = ones(T,1);
data = (data - u*m')./(u*s');
X = data;
[~, ~, HIcrit] = HI_test(X, R, tau);
[supLM, supW, CDGcrit] = CDG_test(X, R, tau);
[supLM, BEcrit] = BE_test(X, R, tau);


%% loop start 
  parfor r = 1: rep
    r
        randn('seed',r+10086 );
        rand('seed',r+10086 );
    %****************************************************************
    % 1. Data generation and normalization for Each DGP
    % ***************************************************************
    % [ data, F, lamtrue ] = DGP_test_tvloading(N, T, h, DGP, lam, sig );
    [ data, F, lamtrue ] = DGP_determine_factors(N, T, h, DGP, lam, sig );
    
    m = mean(data)';         % dim: N x 1
    s = std(data)';          % dim: N x 1
    u = ones(T,1);
    data = (data - u*m')./(u*s');
    X = data; 
    
%     %% determine the optimal number of common factors 
%     [ Rp1, Rp2, Ri1, Ri2, ~, ~, ~, ~] = BN_num_factor( X, Kmax); 
%     RP1(r) = Rp1; 
%     RP2(r) = Rp2; 
%     RI1(r) = Ri1; 
%     RI2(r) = Ri2;
    
    %% our test 
%     [lam0, ~, F0, MM] = mod_test_tvloading(X, R, h , kern);
%     SM(r) = MM;
    
    [SM1r, SM2r, SM3r, SM4r, lam0, F0] = test_common_component(X, R, h , kern); 
    SM1(r) = SM1r;
    SM2(r) = SM2r; 
    SM3(r) = SM3r;
    SM4(r) = SM4r; 
    
    %% Han and Inoue's (2014, ET) test
    [supLM, supW, crit] = HI_test(X, R, tau); 
    HI_LM(r) = supLM; 
    HI_W(r) = supW; 
  %  HI_crit = crit;  %[5% critical value, 10% critical value]
    
    %% Chen, Dolado and Gonzalo's (2014, JOE) test 
    [supLM, supW, crit] = CDG_test(X, R, tau);
    CDG_LM(r) = supLM; 
    CDG_W(r) = supW; 
 %   CDG_crit = crit;  %[5% critical value, 10% critical value]
   
    %% Breitung and Eickmeier's (2011, JOE) test 
    [supLM, crit] = BE_test(X, R, tau);   % remark: supLM: dim: 1 x N 
    BE_LM(r,:) = supLM;  
   % BE_crit = crit;
   % lamT0(:, r) = lam0;
   % F0T(:, r) = F0;

end
% SM
%    meanM = mean(SM)  
%    stdSQ =  std(SM)
meanM12= mean([SM1 SM2, SM3, SM4])
stdM12 = std([SM1 SM2, SM3, SM4])

    criv90=icdf('norm', 0.9 , 0, 1);
    criv95=icdf('norm', 0.95 , 0, 1);
    criv99=icdf('norm', 0.99 , 0, 1);
    SMz90=(SM >criv90 *ones(rep,1));
    SMz95=(SM>criv95 *ones(rep,1)); 
    SMsize90=sum(SMz90)/rep; 
    SMsize95=sum(SMz95)/rep;  
    
    SM1z90=(SM1 >criv90 *ones(rep,1));
    SM1z95=(SM1>criv95 *ones(rep,1)); 
    SM1size90=sum(SM1z90)/rep 
    SM1size95=sum(SM1z95)/rep  
    
    SM2z90=(SM2 >criv90 *ones(rep,1));
    SM2z95=(SM2>criv95 *ones(rep,1)); 
    SM2size90=sum(SM2z90)/rep 
    SM2size95=sum(SM2z95)/rep  
    
    
    
    HILMz90=(HI_LM >HIcrit(2) *ones(rep,1));
    HILMz95=(HI_LM >HIcrit(1) *ones(rep,1));
    HIWz90=(HI_W >HIcrit(2) *ones(rep,1));
    HIWz95=(HI_W >HIcrit(1) *ones(rep,1));
    
     
    HILMsize90=sum(HILMz90)/rep; 
    HILMsize95=sum(HILMz95)/rep; 
    HIWsize90=sum(HIWz90)/rep; 
    HIWsize95=sum(HIWz95)/rep; 
    
    CDGLMz90=(CDG_LM >CDGcrit(2) *ones(rep,1));
    CDGLMz95=(CDG_LM >CDGcrit(1) *ones(rep,1));
    CDGWz90=(CDG_W >CDGcrit(2) *ones(rep,1));
    CDGWz95=(CDG_W >CDGcrit(1) *ones(rep,1));
    
     
    CDGLMsize90=sum(CDGLMz90)/rep; 
    CDGLMsize95=sum(CDGLMz95)/rep; 
    CDGWsize90=sum(CDGWz90)/rep; 
    CDGWsize95=sum(CDGWz95)/rep; 
    
    BELMz90=(BE_LM >BEcrit(2) *ones(rep,N));
    BELMz95=(BE_LM >BEcrit(1) *ones(rep,N));  
     
    BELMsize90=sum(sum(BELMz90)')/(rep*N); 
    BELMsize95=sum(sum(BELMz95)')/(rep*N);  
  
    
    nRP1 = zeros(Kmax,1); 
    nRP2 = zeros(Kmax,1); 
    nRI1 = zeros(Kmax,1); 
    nRI2 = zeros(Kmax,1);
    for rr = 1: Kmax
        nRP1(rr) = sum((RP1 ==rr))/rep; 
        nRP2(rr) = sum((RP2 ==rr))/rep; 
        nRI1(rr) = sum((RI1 ==rr))/rep; 
        nRI2(rr) = sum((RI2 ==rr))/rep; 
    end 
     ERP1 = sum(nRP1.*(1:1:Kmax)')  
     ERP2 = sum(nRP2.*(1:1:Kmax)') 
     ERI1 = sum(nRI1.*(1:1:Kmax)') 
     ERI2 = sum(nRI2.*(1:1:Kmax)') 
      
   SMsize = [ SMsize95 SMsize90 ]*100 
   SM1size = [ SM1size95 SM1size90 ]*100 
   SM2size = [ SM2size95 SM2size90 ]*100 
   
   HI_LMsize = [ HILMsize95 HILMsize90]*100  
   HI_Wsize = [HIWsize95 HIWsize90 ]*100 
   CDG_LMsize = [CDGLMsize95 CDGLMsize90 ]*100  
   CDG_Wsize = [CDGWsize95 CDGWsize90 ]*100 
   BE_Wsize = [BELMsize95 BELMsize90 ]*100
   
  [SMsize HI_LMsize HI_Wsize CDG_LMsize CDG_Wsize BE_Wsize ] 
  
  [ERP1, ERP2, ERI1,ERI2]
 
   toc
     