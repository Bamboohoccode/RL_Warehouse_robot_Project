import gymnasium as gym
from gymnasium import spaces
from gymnasium.envs.registration import register
from gymnasium.utils.env_checker import check_env
import Own_Env as wr
import numpy as np
# Dang ki sau do co the import bang cac dung gym.make()
register(
    id = "warehouse-robot-v0",
    entry_point="v0_warehouse_robot_env:WarehouseRobotEnv" # module_name:class_name
)

class WarehouseRobotEnv(gym.Env):
    metadata = {"render_modes": ["human"], 'render_fps': 4} # La attribute can cho class
    def __init__(self,grid_rows,grid_cols,var_obstacles,render_mode = None):
        self.grid_rows = grid_rows
        self.grid_cols = grid_cols 

        self.render_mode = render_mode

        self.warehouse_robot = wr.WarehouseRobot(grid_rows=grid_rows,grid_cols=grid_cols,obstacles = var_obstacles,fps = self.metadata['render_fps']) 

        self.action_space = spaces.Discrete(len(wr.RobotAction))       

        self.observation_space = spaces.Box(
            low = 0,
            # the limitation for robot ad target
            high=np.array([self.grid_rows-1, self.grid_cols-1, self.grid_rows-1, self.grid_cols-1]),
            shape = (4,),
            dtype= np.int32,
        )


    def reset(self,seed = None,options = None):
        # gym requires this call to control randomness and reproduce scenarios.
        super().reset(seed = seed)

        self.warehouse_robot.reset(seed = seed)

        obs = np.concatenate([self.warehouse_robot.robot_pos,self.warehouse_robot.target_pos]).astype(np.int32)

        info = {} # Cu de do khi can dua thong tin thi dung !!!

        if(self.render_mode == 'human'):
            self.render()
        return obs,info
    
    def step(self,action):

        run = self.warehouse_robot.perform_action(wr.RobotAction(action))

        reward = -1
        terminated = False
        if(run == 1): # Khi dung target thi ham nha ve True
            reward = 200
            terminated = True
        elif(run == 0):
            reward = -100

        obs = np.concatenate([self.warehouse_robot.robot_pos,self.warehouse_robot.target_pos]).astype(np.int32)

        info = {}

        # Neu dung render thi no render cho 1 anh
        if(self.render_mode == 'human'):
            self.warehouse_robot.render()
        return obs,reward,terminated,False,info # False la cu truncate !!!!!!!!
    
    def render(self):
        self.warehouse_robot.render()    

if __name__ == "__main__":

    env = gym.make('warehouse-robot-v0', render_mode=None)

    obs = env.reset()[0]
    rewards = 0
    while(True):
        rand_action = env.action_space.sample()

        obs,reward,terminated,_,_ = env.step(rand_action)
        rewards += reward
        if(terminated):
            break
