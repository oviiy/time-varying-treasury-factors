function [R_p1, R_p2, R_i1, R_i2, LPC1, LPC2, LIC1, LIC2 ] = LIC( Xobs, Rmax, kern, h)
%% This function is used to calculate the information criterion that determines 
%% the optimal number of common factors in time varying factor models. 
%% Corresponding to the paper: Su and WANG (2014, Time varying factor models: Estimation and Inference) 
%% Written by Xia WANG, @SMU, Dec. 30, 2014

%% Input: Xobs: TxN matrix 
%%        kern: =1  uniform; =2,Epa. 
%%        h: bandwidth 
%%        Rmax: the upper bound for the number of factors 
%% Output: LIC1 & LIC2: information criterion 

LPC1 = zeros(Rmax,1); 
LPC2 = zeros(Rmax,1); 
LIC1 = zeros(Rmax,1); 
LIC2 = zeros(Rmax,1); 

[T, N] = size(Xobs);
CNT = min(sqrt(T*h), sqrt(N)); 
rho1 = (N+ T*h)/(N*T*h)*log(N*T*h/(N+ T*h)); 
rho2 = (N+ T*h)/(N*T*h)*log(CNT^2);

%% Step 1: construct Hong and Li's (2005) boundary kernel 

tidx = 1:1:T; 
tidx = tidx'/T; 
w =( tidx *ones(1,T) - ones(T,1) * tidx' )./h;  %% (t-r)/Th
K = kernel(kern, w);                   % dim: TxT (t,r) 
bound = ceil(T*h); 
 
 
if kern ==1 
    fk = @(x) 0.5 ;
elseif kern ==2
    fk = @(x) 0.75 * (1- x.^2) ; 
    Kbar =  (3/5 -3/4* w.^2 +3/8* abs(w).^3 -3/160 * abs(w).^5).* (abs(w) <2);  % Convolution kernel for Epanechnikov kernel, dim: T x T  
elseif kern ==3 
    fk = @(x) 15/16 * (1-x.^2)^2 ;
end 

for rr = 1: bound 
    if kern ==1
        Qv = 0.5*(1+rr/(T*h)); 
    else
        % Qv = integral(fk, -rr/(T*h), 1);
        Qv = quad(fk, -rr/(T*h), 1);
    end
    K(:, rr) = K(:,rr)/Qv; 
end 

for rr = T-bound:T
    if kern ==1 
        Qv = 0.5*((1-rr/T)/h+1); 
    else
       %  Qv = integral(fk, -1, (1-rr/T)/h);
       Qv = quad(fk, -1, (1-rr/T)/h);
    end
    K(:, rr) = K(:,rr)/Qv;      
end 

%% Step 2: construct local principal component analysis 
%% Remark: We use the normalization: Lam_r'*Lam_r/N = I_R,
%%         not the normalization on the factors 

for R = Rmax:-1:1
    lam = zeros(T, N, R); 
    Fest = zeros(T, T, R); 
    Fb = zeros(T, R); 
    e = zeros(T,N); 
    
    for t = 1:T
        %% Step 2.1: first stage, estimate time-varying factor model by nonparametric smoothing 
        Kt = h^(-1/2)* K(:,t).^(1/2);              % dim: T x 1
        Xtld = repmat(Kt, 1, N) .* Xobs;           % dim: T x N
        X2 = Xtld' * Xtld/(N*T);                   % dim: N x N
        [EV, D] = eig(X2);                         % EV(:,i)'* Ffit(:, i) =I, EV's dim: NxN
        lamtild = EV(:,N-R+1: N)*sqrt(N);          % dim: N x R 
        Ftild = Xtld * lamtild/N;                  % dim: T x R 
        lam(t,:,:) = lamtild;
        Fest(t,:,:) = Ftild;
        %% Step 2.2: second stage, estimate common factors by regress Xit on lam_it 
        % recall: Xobs: T x N; lam: T x N x R
        lamb = Xtld'*Xtld* lamtild/(N*T);          % N x R; corresponding to \breve{\Lambda} in the paper
        Fb(t,:) = Xobs(t,:) * lamb * pinv(lamb'* lamb)' ; % dim: 1 x R 
        e(t,:) = Xobs(t,:) - Fb(t,:) * lamb';            % dim: 1 x N
    end
    if R == Rmax 
        sig2 = sum(sum(e.^2))/(N*T);  
    end
    
    V = sum(sum(e.^2))/(N*T); 
    
    LPC1(R) = V + R * sig2 * rho1;
    LPC2(R) = V + R * sig2 * rho2;
    LIC1(R) = log(V) + R * rho1;
    LIC2(R) = log(V) + R * rho2; 
end 
[~,R_p1] = min(LPC1); 
[~,R_p2] = min(LPC2); 
[~,R_i1] = min(LIC1); 
[~,R_i2] = min(LIC2);  
end

