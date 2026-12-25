import { useState } from "react";
import { authApi } from "../../api/auth";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { Alert } from "../../components/ui";

export function AccountProfilePage() {
  const { user, refreshUser } = useAuth();
  const { notify } = useToast();

  const [fullName, setFullName] = useState(user?.full_name || "");
  const [phone, setPhone] = useState(user?.phone || "");
  const [saving, setSaving] = useState(false);

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [pwdError, setPwdError] = useState<string | null>(null);
  const [changingPwd, setChangingPwd] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await authApi.updateProfile({ full_name: fullName.trim(), phone: phone.trim() || null });
      await refreshUser();
      notify("Profile updated.", "success");
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not update profile.", "error");
    } finally {
      setSaving(false);
    }
  };

  const handlePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwdError(null);
    setChangingPwd(true);
    try {
      await authApi.changePassword({ current_password: currentPassword, new_password: newPassword });
      setCurrentPassword("");
      setNewPassword("");
      notify("Password changed successfully.", "success");
    } catch (err) {
      setPwdError(err instanceof Error ? err.message : "Password change failed.");
    } finally {
      setChangingPwd(false);
    }
  };

  return (
    <div className="space-y-6">
      <section className="card-surface p-6">
        <h1 className="font-display text-2xl font-bold text-stone-900">Profile Settings</h1>
        <p className="mt-1 text-sm text-stone-500">{user?.email}</p>

        <form onSubmit={handleSave} className="mt-6 max-w-md space-y-4">
          <div>
            <label htmlFor="prof-name" className="label-text">Full Name</label>
            <input
              id="prof-name"
              required
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="input-field"
            />
          </div>
          <div>
            <label htmlFor="prof-phone" className="label-text">Phone Number</label>
            <input
              id="prof-phone"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              className="input-field"
            />
          </div>
          <button type="submit" disabled={saving} className="btn-primary">
            {saving ? "Saving..." : "Save Changes"}
          </button>
        </form>
      </section>

      <section className="card-surface p-6">
        <h2 className="font-display text-lg font-bold text-stone-900">Change Password</h2>
        {pwdError && (
          <div className="mt-3 max-w-md">
            <Alert variant="error">{pwdError}</Alert>
          </div>
        )}
        <form onSubmit={handlePassword} className="mt-4 max-w-md space-y-4">
          <div>
            <label htmlFor="cur-pwd" className="label-text">Current Password</label>
            <input
              id="cur-pwd"
              type="password"
              required
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              className="input-field"
            />
          </div>
          <div>
            <label htmlFor="new-pwd" className="label-text">New Password (min 8 chars)</label>
            <input
              id="new-pwd"
              type="password"
              required
              minLength={8}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              className="input-field"
            />
          </div>
          <button type="submit" disabled={changingPwd} className="btn-secondary">
            {changingPwd ? "Updating..." : "Update Password"}
          </button>
        </form>
      </section>
    </div>
  );
}
