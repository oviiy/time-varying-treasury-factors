clear
clc
%*************************************************************************
%% This main function is used to do simulation: Determination of the number of factors 
%% Paper title: Time Varying Factor Models (Su and Wang, 2014)
%% Written by Xia WANG, @SMU, Dec. 2014 
%***************************************************************************

N = 200; 
T = 100; 
DGP = 1; 
h =  2.35 * 1/sqrt(12) *T^(-1/5)*N^(-1/10)*1.25^0; 
kern = 2; 

Rmax = 8;                 % The upper bound for the number of factors 
Rtrue = 2; 
if DGP == 5 
    Rtrue = 1; 
end 
rep = 1000; 

%% save Bai and Ng's (2002, Econometrica) optimal number of common factors 
BNp1 = zeros(rep,1);    
BNp2 = zeros(rep,1); 
BNi1 = zeros(rep,1); 
BNi2 = zeros(rep,1); 

%% Save Ahn and Horenstein's (2013, Econometrica) optimal number of common factors 
AHER = zeros(rep,1); 
AHGR = zeros(rep,1); 

%% save Su and Wang's (2014) optimal number of common factors 
Lp1 = zeros(rep,1);    
Lp2 = zeros(rep,1); 
Li1 = zeros(rep,1); 
Li2 = zeros(rep,1); 

%% Save Onatski's (2009) test results 
Kona = zeros(rep,1); 


randn('seed', 2015 );
rand('seed', 2015 );

[ lam, sig ] =  factor_loading_determine_factors( N, T, h, DGP); 


%% loop start 
 for r = 1: rep
    r
    randn('seed',r+10086 );
    rand('seed',r+10086 );
    %****************************************************************
    % 1. Data generation and normalization for Each DGP
    % ***************************************************************
    [ data, F, lamtrue ] = DGP_determine_factors(N, T, h, DGP, lam, sig );
    m = mean(data)';         % dim: N x 1
    s = std(data)';          % dim: N x 1
    u = ones(T,1);
    data = (data - u*m')./(u*s');
    X = data; 
    %***************************************************************
    % 2. Several methods to determine the optimal number of common factors 
    %***************************************************************
    %% 2.1 Bai and Ng's (2002, Econometrica) method 
    [ Rp1, Rp2, Ri1, Ri2, ~, ~, ~, ~] = BN_num_factor( X, Rmax); 
    BNp1(r) = Rp1;    
    BNp2(r) = Rp2; 
    BNi1(r) = Ri1; 
    BNi2(r) = Ri2;  
    %% 2.2 Ahn and Horenstein (2013, Econometrica) method 
    [k_ER, k_GR, ~, ~] = AH( X, Rmax ); 
    AHER(r) = k_ER; 
    AHGR(r) = k_GR; 
    %% 2.3 Su and Wang's (2014) method 
    [R_p1, R_p2, R_i1, R_i2, ~, ~, ~, ~ ] = LIC( X, Rmax, kern, h); 
    Lp1(r) = R_p1;    
    Lp2(r) = R_p2; 
    Li1(r) = R_i1; 
    Li2(r) = R_i2; 
    %% 2.4 Onatski's (2009) method 
    [kopt] = Onatski( X, Rmax)
    Kona(r) = kopt; 
    
    ZZZ= [Li1, Li2,BNp1, BNp2, BNi1, BNi2, Kona, AHER, AHGR]; 
    csvwrite('ZZZ.csv', ZZZ); 
end 

BNT = [BNp1, BNp2, BNi1, BNi2];
AHT = [AHER, AHGR];
SWL = [Li1, Li2];
Kona;


%% results evaluation 

[Li1, Li2,BNp1, BNp2, BNi1, BNi2, Kona, AHER, AHGR]

%% E1: consider sample average, Bai and Ng use sample average 
SWK = mean(SWL,1)
BNK = mean(BNT, 1)  
KonaK = mean(Kona,1)
AHK = mean(AHT,1)  
[SWK, BNK, KonaK, AHK]


%% E2: consider root mean square error, Ahn and Horenstein (2013) use MSE
RMSE_SW = sqrt(mean((SWL-Rtrue).^2,1));
RMSE_BN = sqrt(mean((BNT-Rtrue).^2,1));
RMSE_Kona = sqrt(mean((Kona-Rtrue).^2,1));
RMSE_AH = sqrt(mean((AHT-Rtrue).^2,1)); 
[RMSE_SW, RMSE_BN, RMSE_Kona, RMSE_AH]


%% E3: Corrected estimated frequency 
SW_r = mean((SWL == Rtrue),1); 
BN_r = mean((BNT == Rtrue),1); 
Kona_r = mean((Kona ==Rtrue),1); 
AH_r = mean((AHT == Rtrue),1); 

[SW_r, BN_r, Kona_r, AH_r]

