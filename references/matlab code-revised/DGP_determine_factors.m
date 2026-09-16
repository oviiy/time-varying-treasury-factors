function [ X, Ftrue, lam ] = DGP_determine_factors(N, T, h, DGP, lam, sig )
%% This function is used to generate datas for the simulation studies of the paper 
%% A Nonparametric Test for Structural Changes in Factor Models
%% The basic model:  %% Xit = lam_it * Ft + e_it  
%% Written by Xia WANG, Dec. 17, 2014, @SMU, Singapore
%% Input: lam: Nx r or T x N x r; sig: N x 1 
%% Output: X: T x N; Ftrue: T x r, lam: N x r or T x N x r 

if DGP == 1
   %% lam_i ~ i.i.d.N(0,1) fixed for each rep, so input lam 
   %% Ft = alp* F_{t-1} + u_it, u_it~ i.i.d.N(0,1) 
   %% e_it ~ i.i.d.N(0,1) 
   bpT = 200; 
   e = randn(T,N); 
   b = [0.6,0; 0, 0.3]; 
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1); 
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
       F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end 
   X = F(bpT+1: bpT+T,:)* lam' + e; 
elseif DGP == 2 
   %% lam_i ~ i.i.d.N(0,1) fixed for each rep
   %% Ft = alp* F_{t-1} + u_it, u_it~ i.i.d.N(0,1)
   %% e_it = sig_i* v_it, v_it ~i.i.d.N(0,1), sig_i ~U(0.5, 1.5)
   bpT = 200;  
   b = [0.6,0; 0, 0.3]; 
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end 
   v = randn(T,N);
   sig = 1+ (1:1:N)'/(2*N);    % sigma_i ~ U(0.5,1.5)
   e = ones(T,1)*sig' .* v;
   X = F(bpT+1: bpT+T,:)* lam' + e; 
elseif DGP ==3 
   %% lam_i ~ i.i.d.N(0,1) fixed for each rep
   %% Ft = alp* F_{t-1} + u_it, u_it~ i.i.d.N(0,1)
   %% e_it = sig_i* v_it, v_it ~i.i.d.N(0,1), 
   %% sig_i^2 = (0.2+c_i) +(0.4+c_i)F_1t^2 + (0.2+c_i)*F_2t^2 
   bpT = 200; 
   b = [0.6,0; 0, 0.3];  
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end 
   v = randn(T,N);  
   sig2 = ones(T,1) * (0.2+sig)' + F(bpT+1: bpT+T,1).^2 *(0.1*ones(1,N))  + F(bpT+1: bpT+T,2).^2*(0.2*ones(1,N)) ;   
   e = sqrt(sig2).* v; 
   X = F(bpT+1: bpT+T,:)* lam' + e; 
elseif DGP ==4
   %% lam: T x N x r 
   %% Chen et al.'s (2014) DGP 
   % Xit = A1* F_1t + A2 * F_2t + e_1t,  for t = 1,...T/2 
   % Xit = B1* F_1t + A2 * F_2t + e_1t, for t = T/2+1,...,T 
   % F_1t = 0.8* F_{1t-1}+ u_1t 
   % F_2t = 0.2* F_{2t-1} + u_2t
   % A1~N(0,1); A2~0.9*N(0,1); B1 ~0.8*N(0,1); e_1t ~ i.i.d.N(0,1) 
   bpT = 200;  
   b = [0.6,0; 0, 0.3]; 
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end 
   lam1 = lam(:,:,1); 
   lam2 = lam(:,:,2); 
   e = randn(T, N); 
   X = lam1 .* (F(bpT+1: bpT+T,1) *ones(1, N)) + lam2 .* (F(bpT+1: bpT+T,2) *ones(1, N)) + e;  
elseif DGP ==5 
   %% Breitung and Eickmeier's (2011) process 
   F = randn(T,1); 
   v = randn(T,N); 
   e = (ones(T,1)*sig') .* v;
   X = F *ones(1,N) .* lam + e;
elseif DGP ==6 
   %% Smooth structural changes in factor loadings 
   bpT = 200;  
   b = [0.6,0; 0, 0.3]; 
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end 
    e = 0.5* randn(T, N); 
    e =   randn(T, N); 
  
   X = F(bpT+1: bpT+T,1) *ones(1,N) .* lam(:,:,1) + F(bpT+1: bpT+T,2) *ones(1,N) .* lam(:,:,2)  + e; 
elseif DGP ==7 
   %% abrupt structural change, similar as Han and Innoue (2014) 
   bpT = 200;   
   b = [0.6,0; 0, 0.3];  
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end  
   lam1 = lam(:,:,1); 
   lam2 = lam(:,:,2); 
   v = randn(T,N); 
   e = (ones(T,1)*sig') .* v;
   X = lam1 .* (F(bpT+1: bpT+T,1) *ones(1, N)) + lam2 .* (F(bpT+1: bpT+T,2) *ones(1, N)) + e;  
elseif DGP ==8 
   %% Multiple structural changes 
   bpT = 200;   
   b = [0.6,0; 0, 0.3]; 
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end  
   lam1 = lam(:,:,1); 
   lam2 = lam(:,:,2); 
   e = randn(T,N);  
   X = lam1 .* (F(bpT+1: bpT+T,1) *ones(1, N)) + lam2 .* (F(bpT+1: bpT+T,2) *ones(1, N)) + e;  
elseif DGP ==9 
   %% Multiple structural changes 
   bpT = 200;   
   b = [0.6,0; 0, 0.3];  
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end  
   lam1 = lam(:,:,1); 
   lam2 = lam(:,:,2); 
   e = randn(T,N);  
   X = lam1 .* (F(bpT+1: bpT+T,1) *ones(1, N)) + lam2 .* (F(bpT+1: bpT+T,2) *ones(1, N)) + e;  
 elseif DGP ==10 
   %% Multiple structural changes 
   bpT = 200;   
   b = [0.6,0; 0, 0.3];  
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end  
   lam1 = lam(:,:,1); 
   lam2 = lam(:,:,2); 
   e = randn(T,N);  
   X = lam1 .* (F(bpT+1: bpT+T,1) *ones(1, N)) + lam2 .* (F(bpT+1: bpT+T,2) *ones(1, N)) + e;  
elseif DGP ==11
   bpT = 200;   
   b = [0.6,0; 0, 0.3];  
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end  
   lam1 = lam(:,:,1); 
   lam2 = lam(:,:,2); 
   v = randn(T,N); 
   e = (ones(T,1)*sig') .* v;
   X = lam1 .* (F(bpT+1: bpT+T,1) *ones(1, N)) + lam2 .* (F(bpT+1: bpT+T,2) *ones(1, N)) + e;   
elseif DGP ==12
   bpT = 200;  
   b = [0.6,0; 0, 0.3]; 
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end 
   e = randn(T, N); 
   X = F(bpT+1: bpT+T,1) *ones(1,N) .* lam(:,:,1) + F(bpT+1: bpT+T,2) *ones(1,N) .* lam(:,:,2)  + e; 
elseif DGP == 13
   %% cross sectional dependence + time invariant factor loadings 
   %% follow Chen et al. (2012, JoE) 
   ij = abs([1:1:N]'*ones(1,N) - ones(N,1)*[1:1:N]); 
   V = 0.5.^ij; 
   mu = zeros(N,1); 
   e = MultiNormal(mu, V, T); 
   bpT = 200;  
   b = [0.6,0; 0, 0.3]; 
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1); 
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
       F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end 
   X = F(bpT+1: bpT+T,:)* lam' + e; 
elseif DGP == 14  
    %%  cross sectional dependence + time varying factor loadings 
   ij = abs([1:1:N]'*ones(1,N) - ones(N,1)*[1:1:N]); 
   V = 0.5.^ij; 
   mu = zeros(N,1); 
   e = MultiNormal(mu, V, T); 
    bpT = 200;  
   b = [0.6,0; 0, 0.3]; 
   u = zeros(T+bpT, 2);
   u(:,1) = sqrt(1-b(1,1)^2)*randn(T+bpT, 1); 
   u(:,2) = sqrt(1-b(2,2)^2)*randn(T+bpT, 1);
   F = zeros(T+bpT, 2); 
   for t = 2: T+bpT; 
     F(t,:) = F(t-1,:)* b + u(t, :) ;  
   end 
   e = randn(T, N); 
   X = F(bpT+1: bpT+T,1) *ones(1,N) .* lam(:,:,1) + F(bpT+1: bpT+T,2) *ones(1,N) .* lam(:,:,2)  + e; 
end
Ftrue = F(bpT+1: bpT+T,:); 
end
   

    





