import gymnasium as gym
import numpy as np
import pickle
import matplotlib.pyplot as plt
import random
import v0_warehouse_robot_env as v0_warehouse_robot_env

def run_q(episodes,config,obstacles,is_training = True,render = None):
    env = gym.make("warehouse-robot-v0",
                   render_mode = 'human' if render else None,
                   grid_rows = config['grid_rows'],
                   grid_cols = config['grid_cols'],
                   var_obstacles = obstacles
                   )

    if(is_training):
        #unwrapped là một thuộc tính có sẵn trong mọi môi trường của Gym. Nó đóng vai trò như một "đường tắt" đi xuyên qua 
        # tất cả các lớp Wrapper để chạm trực tiếp vào thực thể của lớp môi trường gốc 
        # (chính là lớp WarehouseRobotEnv mà bạn định nghĩa).
        q = np.zeros((env.unwrapped.grid_rows, env.unwrapped.grid_cols, 
                      env.unwrapped.grid_rows, env.unwrapped.grid_cols, env.action_space.n))
    else:
        f = open('v0_warehouse_solution.pkl','rb')
        q = pickle.load(f)
        f.close()

    lr = 0.9
    epsilon = 1
    discount_factor_g = 0.9 
    epsilon_decay_rate = 2/episodes

    steps_per_episode = np.zeros(episodes)
    for i in range(episodes):
        if(render):
            print(f"Episodes: {i + 1}")
        step_count = 0
        state = env.reset()[0]
        terminated = False
        truncated = False
        while(not terminated and not truncated):
            if(is_training and random.random() < epsilon):
                action = env.action_space.sample()
            else:
                # q_state giu trang thai(tru cot action de lay argmax)
                q_state = tuple(state)
                action = np.argmax(q[q_state])
            
            new_state,reward,terminated,truncated,_ = env.step(action)

            q_state_action_idx = tuple(state) + (action,)# Bat buoc phai co DAU PHAYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYY
            q_new_state_idx = tuple(new_state)

            if is_training:
                # 1. Nếu chạm đích thì tương lai = 0. Ngược lại lấy Q lớn nhất của bước tiếp theo
                max_future_q = 0 if terminated else np.max(q[q_new_state_idx]) # Quan trong
                q[q_state_action_idx] = q[q_state_action_idx] + lr * (reward + np.max(q[q_new_state_idx]) * 
                                                                      discount_factor_g - q[q_state_action_idx])
            
            state = new_state
            if step_count > 1000:
                truncated = True
            step_count+= 1
            if terminated:
                steps_per_episode[i] = step_count

        epsilon = max(epsilon - epsilon_decay_rate, 0)
        if (i + 1) % 1000 == 0:
            print(f">>> Đang train: {i + 1}/{episodes} episodes... (Epsilon: {epsilon:.4f})")
        if(render):
            print(f"Episodes: {i + 1}")
        state = env.reset()[0]
        terminated = False
    env.close()

    sum_steps = np.zeros(episodes)
    for t in range(episodes):
        sum_steps[t] = np.mean(steps_per_episode[max(0, t-100):(t+1)]) # Average steps per 100 episodes
    plt.plot(sum_steps)
    plt.savefig('v0_warehouse_solution.png')

    if is_training:
        # Save Q Table
        f = open("v0_warehouse_solution.pkl","wb")
        pickle.dump(q, f)
        f.close()



if __name__ == '__main__':
    # Config 1 ti ve num_rows va num_cols cung nhu obstacles
    config = {'grid_rows' : 10,
              'grid_cols' : 10}
    obstacles = [(1,0),(1,1),(1,2),(1,3),(1,4),(2,8)] # Nhap cac chuong ngai vat
    run_q(100000,config,obstacles,True,False)
    run_q(10,config,obstacles,False,True)


 

