import type { MembershipType, SetupUser, User } from "~/types";
import { fetchUserInfo } from "~/services/auth";
import { getHttp } from "./http";

export interface SetupUserApiResponse {
  avatar: string;
  username: string;
}

export interface UserApiResponse {
  membership: {
    details: {
      endDate: string;
      type: MembershipType;
      startDate: string;
    } | null;
    isMember: boolean;
  };
}

export async function fetchSetupNewUser(data: { username: string; avatar: string }) {
  const http = getHttp();
  return (await http<SetupUserApiResponse>("/user/setup", {
    method: "post",
    body: data,
  })) as SetupUser;
}

export async function fetchCurrentUser() {
  const http = getHttp();
  // 这里必须在 client 获取 user info
  // 他会触发 token 的刷新
  const logtoUserInfo = await fetchUserInfo();
  const extraInfo = await http<UserApiResponse>("/user", { method: "get" });

  return {
    ...logtoUserInfo,
    ...extraInfo,
    avatar: logtoUserInfo!.picture || "", // Thêm trường avatar, mặc định lấy từ picture (thuộc tính picture tên chưa rõ nghĩa, không thích)
    id: logtoUserInfo!.sub || "", // logto gọi id duy nhất của user là sub, không thích
  } as User;
}
