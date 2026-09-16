function [ lam, sig ] = factor_loading_determine_factors( N, T,h,  DGP)
%% This function is used to generate factor loadings for the simulation studies of the paper 
%% On Time varying Factor Models: Estimation and Inference 
%% Written by Xia WANG, Jan. 5, 2015, @SMU, Singapore 
%% lam: N x r for DGP=1,2,3; and T x N x r for others
if DGP == 1 
   lam = randn(N,2);
   sig = 0;  
elseif DGP == 2
   lam = randn(N,2);
   sig = rand(N,1)+0.5; 
elseif DGP ==3
   lam = randn(N,2); 
   sig = rand(N,1)*0.2; 
elseif DGP ==4 
   lam= zeros(T,N,2); 
   lam1 = zeros(T, N); 
   lam2 = zeros(T, N); 
   Tc = ceil(T/2); 
   lam1i = randn(1,N)+1; 
   lam1(1:Tc, :) = ones(Tc,1)* lam1i;  
   lam1(Tc+1:T,:) = 1* ones(T-Tc,1) *lam1i;  
   lam2 = 0.9* ones(T,1)*randn(1,N); 
   lam(:,:,1) = lam1; 
   lam(:,:,2) = lam2; 
   sig=0; 
elseif DGP==5
   % Breitung and Eickmeier's (2011) single factor model with single
   % structural break 
   lam = zeros(T,N); 
   sig = rand(N,1)+0.5;
   lami = randn(N,1)+1; 
   b=0.5; 
   Tc = ceil(T/2); 
   lam(1:Tc,:) = ones(Tc,1) *lami'; 
   lam(Tc+1:T,:) = b+ ones(T-Tc,1) * lami'; 
elseif DGP ==6
   % Single smooth structural change
   sig = 0; 
   b=1; 
   lam= zeros(T,N,2); 
   lam1 = zeros(T, N); 
   lam2 = zeros(T, N); 
   Tc = (1:1:T)'/T;
   lam1 = ones(T,1)*randn(1, N); 
   uu = (1:1:N)/(2*N)+0.2; 
   mu = ones(T,1) * uu;
   %  lam1 = 1*(1+ exp(-(Tc*ones(1,N)- mu)/0.07)).^(-1);   
   lam2 = b*(1+ exp(-(Tc*ones(1,N)- mu)/0.05)).^(-1);
  % lam2 = b*(1+ exp(-(Tc*ones(1,N)- mu)/0.05)).^(-1)-0.5*b; 
   lam(:,:,1) = lam1; 
   lam(:,:,2) = lam2;
elseif DGP == 7
   %% Single sudden structural break 
   sig = rand(N,1)+0.5; 
   Tc = ceil(T/2); 
   b=1;
   lam = zeros(T,N,2); 
   lam1 = zeros(T, N); 
   lam2 = zeros(T, N);  
   lami = randn(N,1)+1;   
   lam1(1:Tc,:) = ones(Tc,1) *lami'; 
   lam1(Tc+1:T,:) = b + ones(T-Tc,1) * lami'; 
   lami2 = randn(N,1)+1;
   lam2(1:Tc,:) = ones(Tc,1) *lami2'; 
   lam2(Tc+1:T,:) = b + ones(T-Tc,1) * lami2';
   lam(:,:,1) = lam1; 
   lam(:,:,2) = lam2;
elseif DGP ==8 
   %% multiple structural changes 
   sig = 0;
   Ti = (1:1:T)'; 
   T1c = ceil(0.2*T); 
   T2c = ceil(0.3*T); 
   T3c = ceil(0.2*T); 
   T4c = ceil(0.4*T); 
   T5c = ceil(0.6*T); 
   T6c = ceil(0.8*T); 
   lam = zeros(T,N,2); 
   lam1 = zeros(T,N); 
   lam2 = zeros(T,N); 
   lami = randn(N,1)+1; 
   lami2 = randn(N,1)+1; 
   b=1;               % b = 1,2,4
   b1 =0.5*b; 
   b2 = -0.5*b;  
   lam1 = ((Ti>T5c & Ti < T6c) )*(ones(1,N)*b1) + (Ti >T3c & Ti < T4c)*(ones(1,N)* b2) + ones(T,1)*lami'; 
   lam2 = ones(T,1)*lami2'; 
   lam(:,:,1) = lam1; 
   lam(:,:,2) = lam2;
elseif DGP ==9
   %% smooth structural changes 
   sig = 0; 
   lam= zeros(T,N,2); 
   lam1 = zeros(T, N); 
   lam2 = zeros(T, N); 
   Tc = (1:1:T)'/T;
   lam1 = 2- 2/(2*pi*10^2)^(1/2)*exp(-0.5*10^2*((Tc-0.5)*randn(1,N)).^2); 
   lam2 = ones(T,1)*randn(1,N);
   lam(:,:,1) = lam1; 
   lam(:,:,2) = lam2;
elseif DGP ==10
    %% smooth transition with multi-shift
   sig = 0; 
   Ti = (1:1:T)'/T; 
   T1 =  0.2; 
   T2 =  0.4; 
   T3 =  0.6; 
   T4 =  0.8; 
   b=2; 
   lam= zeros(T,N,2); 
   lam1 = zeros(T, N); 
   lam2 = zeros(T, N); 
   lami = randn(N,1)+1; 
   Gn = 1./(1+ exp(-1000 *(Ti-T1).*(Ti-T2).* (Ti-T3).* (Ti-T4)));    %dim: T x 1  
   lam1 = ones(T,1)*lami' +  Gn*b*ones(1,N); 
   lam2 = ones(T,1)* randn(1,N); 
   lam(:,:,1) = lam1; 
   lam(:,:,2) = lam2;
elseif DGP == 11
    %% local power 1: g_i(t/T) same as DGP 7 
    c = 4;              % c = 0.5, 1, 2, 4 
    aNT = T^(-1/2)*N^(-1/4)*h^(-1/4);  % convergence rate of our test 
     
   sig = rand(N,1)+0.5; 
   Tc = ceil(T/2); 
   lam = zeros(T,N,2); 
   lam1 = zeros(T, N); 
   lam2 = zeros(T, N);  
   lami1 = randn(N,1)+1;
   git1 = zeros(T,N); 
   git1(Tc+1:T, :) =  ones(T-Tc,N); 
   lam1 = ones(T,1)*lami1' + aNT * c * git1; 
   
   lami2 = randn(N,1)+1;
   git2 = zeros(T,N); 
   git2(Tc+1:T, :) =  ones(T-Tc, 1)*ones(1,N); 
   lam2 = ones(T,1)*lami2' + aNT * c * git2; 
   lam(:,:,1) = lam1; 
   lam(:,:,2) = lam2;
elseif DGP == 12; 
    %% local power 2: g_i(t/T) same as DGP 6
   c = 4;              % c = 0.5, 1, 2, 4 
   aNT = T^(-1/2)*N^(-1/4)*h^(-1/4);  % convergence rate of our test 
   sig = 0; 
   lam= zeros(T,N,2); 
   lam1 = zeros(T, N); 
   lam2 = zeros(T, N); 
   Tc = (1:1:T)'/T;
   lam1 = ones(T,1)*randn(1, N); 
   mu = ones(T,N) * 0.5;
   git = (1+ exp(-(Tc*ones(1,N)- mu)/0.05)).^(-1); 
   lam2 = ones(T,1)*randn(1, N) + aNT * c * git;
   lam(:,:,1) = lam1; 
   lam(:,:,2) = lam2;
elseif DGP == 13; 
    %% time-invariant factor loadings + cross sectional dependence 
    lam = randn(N,2);
    sig = 0; 
elseif DGP == 14; 
    %% factor loadings with smooth structural changes (DGP6) + cross sectional dependence 
   sig = 0; 
   c = 2;              % c = 1,2, 4 
   lam= zeros(T,N,2); 
   lam1 = zeros(T, N); 
   lam2 = zeros(T, N); 
   Tc = (1:1:T)'/T;
   lam1 = ones(T,1)*randn(1, N); 
   uu = (1:1:N)/(2*N)+0.2; 
   mu = ones(T,1) * uu;
   lam2 = c*(1+ exp(-(Tc*ones(1,N)- mu)/0.05)).^(-1); 
   lam(:,:,1) = lam1; 
   lam(:,:,2) = lam2;
end 




end

