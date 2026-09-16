function [ F_tv, lam_tv, F0,  lam0, Hr, Hlam, HF, var_lam, var_F, CI_F_up, CI_F_low, CI_lam_up, CI_lam_low] = local_PCA_update(Xobs, h, kern, R, lamtrue, Ftrue)
%% This function is used to implement the Local Principal Component Procedure 
%% On Time Varying Factor Models: Estimation and Inference 
%% Written by Xia WANG, January 5, 2015, @SMU, Singapore 
%% Input: Xobs- data matrix, T x N 
%         h-bandwidth 
%         kern-kernel =1 uniform; = 2 Epa. 
%         R- number of common factors 
%         lamtrue- dim: T x N x r, true factor loadings, if we don't know
%         the true value, then put 0; 
%         Ftrue- dim: T x r, true common factors, if we don't know
%         the true value, then put 0; 

%% Output: F_tv: Common factors estimated by using local PCA, dim: T x r 
%          lam_tv: time varying factor loadings, dim: T x N x r 
%          F0: common factors estimated by the traditional PCA, dim: T x r 
%          lam0: time invariant factor loadings, estimated by PCA, dim: N x r 
%          Hr: the R x R rotation matrix, dim: T x R x R 
%          Hlam, Rotated true factor loadings T x N x R
%          HF, Rotated common factors, T x R 
[T, N] = size(Xobs);

%% Step 1: construct Hong and Li's (2005) boundary kernel 
tidx = 1:1:T; 
tidx = tidx'/T; 
w =( tidx *ones(1,T) - ones(T,1) * tidx' )./h;  %% (t-r)/Th
K = kernel(kern, w);                   % dim: TxT (t,r) 
bound = ceil(T*h); 

lamtemp = permute(lamtrue, [2,3,1]);    % dim: N x R x T 

if kern ==1 
    fk = @(x) 0.5 ;
    K1= 1/2;   % K1 =int[K(u)^2]du 
    K2 = 7/24;  % K2 = int[\int K(t)K(t+u)dt]^2 d
elseif kern ==2
    fk = @(x) 0.75 * (1- x.^2) ; 
    Kbar =  (3/5 -3/4* w.^2 +3/8* abs(w).^3 -3/160 * abs(w).^5).* (abs(w) <2);  % Convolution kernel for Epanechnikov kernel, dim: T x T  
    K1 =3/5; 
    K2 =0.4191; 
elseif kern ==3 
    fk = @(x) 15/16 * (1-x.^2)^2 ;
    K1 =  (1-4/3+6/5-4/7+1/9)*2*(15/16)^2; 
    K2 = 0.5116; 
end 

for rr = 1: bound 
    if kern ==1
        Qv = 0.5*(1+rr/(T*h)); 
    else
        Qv = integral(fk, -rr/(T*h), 1);
    end
    K(:, rr) = K(:,rr)/Qv; 
end 

for rr = T-bound:T
    if kern ==1 
        Qv = 0.5*((1-rr/T)/h+1); 
    else
        Qv = integral(fk, -1, (1-rr/T)/h);
    end
    K(:, rr) = K(:,rr)/Qv;      
end 

%% Step 2 Construct local principal component analysis 
%% Remark: We use the normalization: F_r'* F_r/T = I_r 
%%         differs from the normalization in determining the number of factors 
lam = zeros(T, N, R); 
Fest = zeros(T, T, R); 
Fb = zeros(T, R); 
Hr = zeros(T, R, R); 
Hlam = zeros(T,N,R); 
HF = zeros(T, R); 
sig_lam = zeros(T, N, R, R); 
sig_F = zeros(T, R, R); 
var_lam = zeros(T, N, R); 
var_F = zeros(T, R); 
CI_F_up = zeros(T, R); 
CI_F_low = zeros(T, R); 
CI_lam_up = zeros(T, N, R); 
CI_lam_low = zeros(T, N, R); 
for t = 1 : T
    %% Step 2.1 first stage, estimate the time varying factor model by nonparametric smoothing 
    Kt = h^(-1/2)* K(:,t).^(1/2);              % dim: T x 1
    Xtld = repmat(Kt, 1, N) .* Xobs;           % dim: T x N
    X2 = Xtld* Xtld'/(N*T);                     % dim: T x T
    [EV, D] = eig(X2);                         % EV's dim: T x T, D: diag, 
    %  diag(D(T-5+1: T, T-5+1: T))
    Ftild = EV(:,T-R+1: T)*sqrt(T);            % dim: T x R 
    % tttt = Ftild'*Ftild/T
    lamtild = (Ftild' * Xtld/T)';              % dim: N x R 
    lam(t,:,:) = lamtild;
    Fest(t,:,:) = Ftild;
    %% Step 2.2 Second stage, estimate the common factors by regress Xit on lam_it
    Fb(t,:) = Xobs(t,:) * lamtild * pinv(lamtild'* lamtild)' ; % dim: 1 x R 
    
    %% Step 2.3 calculate the rotation matrix Hr 
    if (isequal(lamtrue,0)==0) && (isequal(Ftrue,0)==0)
        V1 = D(T-R+1: T, T-R+1: T);    % remark: D is a diag matrix
        % VNT = rot90(V1,2);             % R x R diag matrix of the first R largest eigvalue of Xtld*Xtld'/NT in decreasing order
        VNT = V1; 
        Fr = repmat(Kt, 1, R).* Ftrue;           % dim: T x R 
        sF = Fr'*Fr/(T);
%         L = chol(sF); 
%        % pinv(L)
%         Fr = Fr * pinv(L);
%          
%         Lamr = lamtemp(:,:,t)*L';     % dim: N x R 
         Lamr = lamtemp(:,:,t);     % dim: N x R 
        % tttt=Fr'*Fr/T
        if abs(corr(Fr(:,1), Ftild(:,1)))< abs(corr(Fr(:,1), Ftild(:,2)))
           Fr = fliplr(Fr);
           Lamr = fliplr(Lamr); 
          % VNT = rot90(VNT,2); 
        end
        % Lamr = fliplr(Lamr);
        
        % size(repmat(Kt, 1, R))
        % size(Ftrue)
        %             LLL= (Lamr'* Lamr/N)
        %             FFF= (Fr' * Ftild/T)
        %             VVV= pinv(VNT)
        
        Hrr = (Lamr'* Lamr/N)* (Fr' * Ftild/T)* pinv(VNT);   % dim: R x R
        
        %% Step 2.4 Rotate the true value
        Hlamt = (pinv(Hrr) * Lamr')';    % dim: N x R
        HFt = Hrr' * Fr(t,:)'*sqrt(h);         % dim: R x 1
        Hr(t,:,:) = Hrr;
        Hlam(t,:,:) = Hlamt;
        HF(t,:) = HFt';
    end

    %% Step 3: Calculate the asymptotic variance  
    % Remark: we follow Bai's (2003, Econometrica) estimator for variance 
    % assume no serial correlation 
    
    % asymptotic variance for factor loadings 
    e = Xtld - Ftild* lamtild';        % dim: T x N, e^(t) 
    FF1 = kron(ones(R,1), Ftild');     % dim: R^2 x T
    FF2 = kron(Ftild', ones(R,1));     % dim: R^2 x T 
    temp = (FF1.* FF2 * e.^2/T)';           % dim: N x R^2 
    sig_lam(t, :,:,:) = K1 * reshape(temp, [N, R, R]); 
    
    % asymptotic variance for common factors
    et = Xobs(t,:) - Fb(t,:) * lamtild';
    e(t,:) = et;   % dim: 1 x N 
    lam1 = kron(ones(R,1), lamtild');      % dim: R^2 x N
    lam2 = kron(lamtild', ones(R,1));      % dim: R^2 x N
    temp = (lam1.* lam2 * et'.^2/N)';       % dim: R^2 x 1 
%    LLL=  pinv(lamtild' * lamtild/N)
%  TTTT = reshape(temp, [R,R])
%     VVVV=pinv(VNT)
% sum(et.^2)
% reshape(temp, [R,R])
    v_c_F = pinv(lamtild' * lamtild/N) * reshape(temp, [R,R]) * pinv(lamtild' * lamtild/N); 
    sig_F(t,:,:) = v_c_F ;  % dim: 1 x R x R
    %% Step 4: Construct confidential interval 
    crit95 = icdf('norm', 0.975 , 0, 1);       % use two-side critical value 
    crit90 = icdf('norm', 0.95 , 0, 1);
    
    crit = crit95; 
    % calculate variance: i.e., the diagonal element of var-covariance
    % matrix 
    var_lamt = K1 * (Ftild'.* Ftild' * e.^2/T)';    % dim: N x R
    var_lam(t,:,:) = var_lamt;       % dim: N x R 
    
    var_Ft = diag(v_c_F);     % dim: R x 1
    var_F(t,:) = var_Ft';     %dim: 1x R  
    CI_F_up(t, :) = Fb(t,:) + crit * sqrt(var_Ft)'* N^(-1/2); 
    CI_F_low(t, :) = Fb(t,:) - crit * sqrt(var_Ft)'* N^(-1/2);
    CI_lam_up(t,:,:) = lamtild + crit * sqrt(var_lamt)*T^(-1/2) * h^(-1/2); 
    CI_lam_low(t,:,:) = lamtild - crit * sqrt(var_lamt)*T^(-1/2) * h^(-1/2); 
     
end
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
F1 = kron(ones(R,1), Fb');      % dim: R^2 x T
F2 = kron(Fb', ones(R,1));      % dim: R^2 x T
Phi = reshape((F1.* F2 * e.^2/T)', [R,R,N]);       % dim: R x R x N 
F_tv = Fb;              % dim: T x R 
lam_tv = lam;           % dim: T x N x R 

% F_tv'*F_tv/T
% 
% HF'*HF/T

%% Additional: The tranditional PCA estimators 
X2 = Xobs * Xobs'/(N*T);       % dim: T x T 
[Ev, D] = eig(X2); 
%  diag(D)
VV = rot90(D(T-R+1: T, T-R+1: T),2); 
F0 = Ev(:, T-R+1:T) * sqrt(T);      % dim: T x R 
lam0 = (F0' *  Xobs/T)';                % dim: N x R 